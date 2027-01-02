using PodereBot.Lib.Common;
using PodereBot.Services;

internal class HeatingProgramDaemon(
    ILogger<HeatingProgramDaemon> logger,
    IConfiguration configuration,
    Database db,
    HeatingDriver heatingDriver,
    BoilerNotifier notifier
) : BackgroundService
{
    private readonly TimeSpan daemonPollInterval = TimeSpan.FromSeconds(configuration.GetValue<int?>("Heating:PollIntervalSeconds") ?? 10);
    private readonly TimeSpan thresholdTolerance = TimeSpan.FromSeconds(configuration.GetValue<int?>("Heating:ToleranceSeconds") ?? 600);
    private readonly TimeSpan endSafetyWindow = TimeSpan.FromMinutes(
        Math.Max(0, configuration.GetValue<int?>("Heating:EndSafetyMinutes") ?? HeatingPolicies.DefaultEndSafetyMinutes)
    );
    private readonly AntifreezeOptions antifreeze = OptionsReader.ReadAntifreeze(configuration);
    private TimeSpan actionDelay = TimeSpan.Zero;
    private HeatingInterval? lastInterval;
    private bool antifreezeActive;
    // A restart (deploy or power cut) can leave the boiler off while the timed switch is still
    // running: the deadline is the intent, so it is re-asserted once per process.
    private bool timedSwitchReasserted;

    public void ToggleHeating(bool enabled)
    {
        heatingDriver.SwitchHeating(enabled);
        actionDelay = TimeSpan.Zero;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using PeriodicTimer timer = new(daemonPollInterval);
        do
        {
            try
            {
                var temperature = await heatingDriver.GetOperationalTemperature(stoppingToken);

                // Antifreeze takes precedence over the schedule, over its suspension and over any manual switch.
                if (temperature is float measured)
                {
                    if (!antifreezeActive && HeatingPolicies.AntifreezeShouldEngage(measured, antifreeze))
                    {
                        antifreezeActive = true;
                        logger.LogInformation("antifreeze engaged at {t} C, boiler forced on", measured);
                        ToggleHeating(true);
                    }
                    else if (antifreezeActive && HeatingPolicies.AntifreezeShouldRelease(measured, antifreeze))
                    {
                        antifreezeActive = false;
                        logger.LogInformation("antifreeze released at {t} C", measured);
                        // A timed manual switch keeps the boiler on: releasing the antifreeze must not undo it.
                        if (
                            !HeatingPolicies.TimedHeatingActive(db.Data.ManualHeatingUntilUtc, DateTime.UtcNow)
                            && (db.Data.HeatingProgram == null || db.Data.HeatingProgram.IsSuspended)
                        )
                            ToggleHeating(false);
                    }
                }

                if (antifreezeActive)
                    continue;

                var data = db.Data;
                var nowUtc = DateTime.UtcNow;
                var timedActive = HeatingPolicies.TimedHeatingActive(data.ManualHeatingUntilUtc, nowUtc);
                if (!timedActive)
                    timedSwitchReasserted = false;

                // The timed manual switch has no setpoint: it keeps the boiler on until its deadline.
                if (HeatingPolicies.TimedHeatingExpired(data.ManualHeatingUntilUtc, nowUtc))
                {
                    logger.LogInformation("timed manual heating expired");
                    db.Edit(d =>
                    {
                        d.ManualHeatingUntilUtc = null;
                        d.ManualHeatingActive = false;
                    });
                    if (heatingDriver.IsBoilerActive())
                        ToggleHeating(false);
                    _ = notifier.NotifyTimedEndAsync();
                    lastInterval = null;
                    continue;
                }

                if (timedActive)
                {
                    // The program wins: an interval starting during the timer cancels it for good.
                    if (HeatingPolicies.ProgramOwnsBoiler(data.HeatingProgram))
                    {
                        logger.LogInformation("timed manual heating cancelled by the program");
                        db.Edit(d => d.ManualHeatingUntilUtc = null);
                        _ = notifier.NotifyTimedCancelledAsync();
                    }
                    else
                    {
                        if (!timedSwitchReasserted)
                        {
                            timedSwitchReasserted = true;
                            if (!heatingDriver.IsBoilerActive())
                            {
                                ToggleHeating(true);
                                _ = notifier.NotifyAsync(
                                    true,
                                    $"· accensione a tempo in corso fino alle <b>{data.ManualHeatingUntilUtc!.Value.ToLocalTime():HH:mm}</b>."
                                );
                            }
                        }
                        // Nothing else owns the boiler while the timer runs.
                        lastInterval = null;
                        continue;
                    }
                }

                // If there is no program, quit
                if (data.HeatingProgram == null || data.HeatingProgram.IsSuspended)
                    continue;

                // If temperature is not available, quit
                if (temperature == null)
                {
                    logger.LogTrace("no temperature data");
                    continue;
                }

                var currentInterval = data.HeatingProgram.GetCurrentInterval();
                var nowLocal = DateTime.Now;
                var insideEndSafetyWindow =
                    currentInterval != null && HeatingPolicies.InsideEndSafetyWindow(currentInterval, nowLocal, endSafetyWindow);
                //* Entered a new interval
                if (currentInterval != null && lastInterval == null)
                {
                    logger.LogTrace("entered a new interval {i}", currentInterval.ToCodeString());
                    db.Edit(d =>
                    {
                        d.ManualHeatingActive = false;
                        d.ManualHeatingUntilUtc = null;
                    });
                    if (temperature < currentInterval.Temperature - 0.5 && !insideEndSafetyWindow)
                    {
                        ToggleHeating(true);
                    }
                    else if (insideEndSafetyWindow)
                    {
                        logger.LogTrace("skipping start of interval {i}: less than {m} minutes left", currentInterval.ToCodeString(), endSafetyWindow.TotalMinutes);
                    }
                }
                //* Exited from the current interval
                else if (currentInterval == null && lastInterval != null)
                {
                    logger.LogTrace("exited interval");
                    ToggleHeating(false);
                }
                //* Currently in an interval
                else if (currentInterval != null)
                {
                    var boilerActive = heatingDriver.IsBoilerActive();
                    if (boilerActive)
                    {
                        if (temperature > currentInterval!.Temperature && actionDelay >= thresholdTolerance)
                        {
                            ToggleHeating(false);
                        }
                        else if (temperature <= currentInterval!.Temperature)
                        {
                            actionDelay = TimeSpan.Zero;
                        }
                    }
                    else
                    {
                        if (
                            temperature < currentInterval!.Temperature
                            && actionDelay >= thresholdTolerance
                            && !insideEndSafetyWindow
                        )
                        {
                            ToggleHeating(true);
                        }
                        else if (temperature >= currentInterval!.Temperature)
                        {
                            actionDelay = TimeSpan.Zero;
                        }
                    }
                }

                lastInterval = currentInterval;
                actionDelay = actionDelay.Add(daemonPollInterval);
            }
            catch (Exception ex)
            {
                logger.LogWarning("failed with exception message {e}. Good luck next round!", ex.Message);
            }
        } while (!stoppingToken.IsCancellationRequested && await timer.WaitForNextTickAsync(stoppingToken));
    }
}
