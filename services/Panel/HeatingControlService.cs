using PodereBot.Lib.Common;

namespace PodereBot.Services.Panel;

internal sealed record HeatingIntervalInput(
    int HoursFrom,
    int MinutesFrom,
    int HoursTo,
    int MinutesTo,
    double Temperature
);

/// <summary>
/// Heating changes requested from the panel, with the same rules as the Telegram command but
/// without the confirmation flow: the panel confirms in its own UI.
/// </summary>
internal sealed class HeatingControlService(HeatingDriver driver, Database db, ILogger<HeatingControlService> logger)
{
    private const double MinTemperature = 5;
    private const double MaxTemperature = 30;
    public const int MinTimedMinutes = 30;
    public const int MaxTimedMinutes = 240;

    public void SetBoiler(bool on)
    {
        // The program owns the boiler while an interval runs: manual control would be undone
        // within one poll and the panel would lie about the state.
        if (on && HeatingPolicies.ProgramOwnsBoiler(db.Data.HeatingProgram))
            throw new PanelValidationException("Programma in corso: la caldaia è gestita dal programma.");

        // An indefinite switch-off is how a timed switch is interrupted, so the reverse is refused:
        // it would silently drop the deadline the user asked for.
        if (on && HeatingPolicies.TimedHeatingActive(db.Data.ManualHeatingUntilUtc, DateTime.UtcNow))
            throw new PanelValidationException(
                $"Accensione a tempo fino alle {FormatLocal(db.Data.ManualHeatingUntilUtc)}: spegni per restare accesa senza scadenza."
            );

        driver.SwitchHeating(on);
        db.Edit(d =>
        {
            d.ManualHeatingActive = on;
            if (!on)
                d.ManualHeatingUntilUtc = null;
        });
        logger.LogInformation("boiler switched {s} from the panel", on ? "on" : "off");
    }

    /// <summary>Turns the boiler on for a fixed time, exactly like a manual switch with an automatic off.</summary>
    public DateTime SetBoilerFor(int minutes)
    {
        if (minutes is < MinTimedMinutes or > MaxTimedMinutes)
            throw new PanelValidationException($"La durata deve stare tra {MinTimedMinutes} e {MaxTimedMinutes} minuti.");

        if (HeatingPolicies.ProgramOwnsBoiler(db.Data.HeatingProgram))
            throw new PanelValidationException("Programma in corso: la caldaia è gestita dal programma.");

        var untilUtc = DateTime.UtcNow.AddMinutes(minutes);
        driver.SwitchHeating(true);
        db.Edit(d =>
        {
            d.ManualHeatingUntilUtc = untilUtc;
            d.ManualHeatingActive = true;
        });
        logger.LogInformation("timed boiler switch set from the panel for {m} minutes", minutes);
        return untilUtc;
    }

    public void SetSuspended(bool suspended)
    {
        if (db.Data.HeatingProgram == null)
            throw new PanelValidationException("Nessun programma impostato.");

        db.Edit(d => d.HeatingProgram!.IsSuspended = suspended);
        // Suspending the program must not undo a timed switch the user asked for.
        if (suspended && !HeatingPolicies.TimedHeatingActive(db.Data.ManualHeatingUntilUtc, DateTime.UtcNow))
            driver.SwitchHeating(false);
    }

    public void SetProgram(IEnumerable<HeatingIntervalInput> inputs)
    {
        var intervals = new List<HeatingInterval>();
        foreach (var input in inputs)
        {
            if (input.HoursFrom is < 0 or > 24 || input.HoursTo is < 0 or > 24)
                throw new PanelValidationException("Le ore devono stare tra 00 e 24.");
            if (input.MinutesFrom is < 0 or > 59 || input.MinutesTo is < 0 or > 59)
                throw new PanelValidationException("I minuti devono stare tra 00 e 59.");
            if (input.HoursFrom == 24 && input.MinutesFrom != 0)
                throw new PanelValidationException("Le 24:00 non possono avere minuti.");
            if (input.HoursTo == 24 && input.MinutesTo != 0)
                throw new PanelValidationException("Le 24:00 non possono avere minuti.");
            if (input.Temperature < MinTemperature || input.Temperature > MaxTemperature)
                throw new PanelValidationException($"La temperatura deve stare tra {MinTemperature} e {MaxTemperature} °C.");

            intervals.Add(
                new HeatingInterval
                {
                    HoursFrom = input.HoursFrom,
                    MinutesFrom = input.MinutesFrom,
                    HoursTo = input.HoursTo,
                    MinutesTo = input.MinutesTo,
                    Temperature = (float)Math.Round(input.Temperature, 1),
                }
            );
        }

        if (intervals.Count == 0)
            throw new PanelValidationException("Aggiungi almeno una fascia.");

        intervals.Sort((a, b) => a.FromTimestamp.CompareTo(b.FromTimestamp));
        if (!HeatingProgram.TryBuild(intervals, out var program) || program == null)
            throw new PanelValidationException("Le fasce non possono sovrapporsi e devono iniziare prima di finire.");

        db.Edit(d =>
        {
            d.HeatingProgram = program;
            d.ManualHeatingActive = false;
        });
        logger.LogInformation("heating program replaced from the panel ({c} intervals)", intervals.Count);
    }

    public void ClearProgram()
    {
        var running = db.Data.HeatingProgram?.GetCurrentInterval() != null;
        db.Edit(d =>
        {
            d.HeatingProgram = null;
            d.ManualHeatingActive = false;
            d.ManualHeatingUntilUtc = null;
        });

        if (running)
            driver.SwitchHeating(false);
        logger.LogInformation("heating program removed from the panel");
    }

    private static string FormatLocal(DateTime? utc) => utc is DateTime value ? value.ToLocalTime().ToString("HH:mm") : "--:--";
}
