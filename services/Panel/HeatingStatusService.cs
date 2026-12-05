using System.Text.Json;
using PodereBot.Lib.Common;

namespace PodereBot.Services.Panel;

internal sealed record HeatingAlert(string Id, string Title, string Detail, string Target);

/// <summary>Heating state and its warnings, computed with the same policies the daemon uses.</summary>
internal sealed class HeatingStatusService(HeatingDriver driver, Database db, IConfiguration configuration)
{
    private readonly AntifreezeOptions antifreeze = OptionsReader.ReadAntifreeze(configuration);
    private readonly BoilerAlertOptions boilerAlert = OptionsReader.ReadBoilerAlert(configuration);
    private readonly TemperatureBandOptions band = OptionsReader.ReadTemperatureBand(configuration);

    public AntifreezeOptions Antifreeze => antifreeze;
    public TemperatureBandOptions Band => band;

    public async Task<HeatingState> ReadAsync(CancellationToken cancellationToken = default)
    {
        var data = db.Data;
        var temperature = await driver.GetOperationalTemperature(cancellationToken);
        var boiler = driver.IsBoilerActive();
        var onFor = data.BoilerSinceUtc is DateTime since ? DateTime.UtcNow - since : (TimeSpan?)null;
        var program = data.HeatingProgram;
        var alerts = new List<HeatingAlert>();

        if (boiler && onFor != null && HeatingPolicies.BoilerRunningTooLong(onFor.Value, boilerAlert))
            alerts.Add(
                new HeatingAlert(
                    "boiler-long",
                    "Caldaia accesa da troppo",
                    $"{onFor.Value.TotalHours:0.0} h · massimo {boilerAlert.MaxContinuousHours:0.#} h",
                    "heating"
                )
            );

        if (temperature is float measured)
        {
            if (HeatingPolicies.IsOutOfBand(measured, band))
                alerts.Add(
                    new HeatingAlert(
                        "temperature-band",
                        "Temperatura fuori banda",
                        $"{measured:0.0} °C · banda {band.MinCelsius:0.#}–{band.MaxCelsius:0.#} °C",
                        "heating"
                    )
                );

            if (antifreeze.Enabled && HeatingPolicies.AntifreezeShouldEngage(measured, antifreeze))
                alerts.Add(
                    new HeatingAlert(
                        "antifreeze",
                        "Antigelo attivo",
                        $"{measured:0.0} °C sotto la soglia di {antifreeze.ThresholdCelsius:0.#} °C",
                        "heating"
                    )
                );
        }

        if (program?.IsSuspended == true)
            alerts.Add(new HeatingAlert("program-suspended", "Programma sospeso", "Controllo manuale attivo", "heating"));

        return new HeatingState(
            temperature,
            boiler,
            onFor,
            data.IsManuallyOn(DateTime.UtcNow),
            data.ManualHeatingUntilUtc,
            program,
            alerts
        );
    }
}

internal sealed record HeatingState(
    double? Temperature,
    bool BoilerActive,
    TimeSpan? BoilerOnFor,
    bool Manual,
    DateTime? ManualUntil,
    HeatingProgram? Program,
    IReadOnlyList<HeatingAlert> Alerts
);

/// <summary>Reads the updater state file so the panel can show the running version and the last run.</summary>
internal sealed class UpdateStateStore(IHostEnvironment environment, ILogger<UpdateStateStore> logger)
{
    private static readonly JsonSerializerOptions JsonOptions = new() { PropertyNameCaseInsensitive = true };

    private readonly string statePath = Path.Join(environment.ContentRootPath, "update-state.json");

    // The updater writes this next to the publish output; a local demo can keep it in the content root.
    private readonly string[] buildPaths =
    [
        Path.Join(AppContext.BaseDirectory, "version.json"),
        Path.Join(environment.ContentRootPath, "version.json"),
    ];

    public PanelUpdateDto Read()
    {
        var state = ReadState();
        var build = ReadBuild();
        return new PanelUpdateDto(
            state?.Result,
            Short(state?.FromSha),
            Short(build?.Sha ?? state?.ToSha),
            ParseUtc(state?.LastRunUtc),
            state?.Reason,
            ParseUtc(build?.BuiltAtUtc)
        );
    }

    public string Version
    {
        get
        {
            // version.json is the build actually running. update-state.json is only a fallback
            // when the last run was a successful update or a no-op at the current commit.
            var build = ReadBuild();
            if (build?.Sha is { Length: > 0 } sha)
                return Short(sha) ?? "locale";

            var state = ReadState();
            return state?.Result is "updated" or "noop" ? Short(state.ToSha) ?? "locale" : "locale";
        }
    }

    private UpdateStateFile? ReadState() => ReadFile<UpdateStateFile>(statePath, "update state");

    private BuildInfoFile? ReadBuild()
    {
        foreach (var path in buildPaths)
        {
            var build = ReadFile<BuildInfoFile>(path, "build info");
            if (build != null)
                return build;
        }
        return null;
    }

    private T? ReadFile<T>(string path, string label)
        where T : class
    {
        try
        {
            if (!File.Exists(path))
                return null;
            return JsonSerializer.Deserialize<T>(File.ReadAllText(path), JsonOptions);
        }
        catch (Exception ex)
        {
            logger.LogDebug("unable to read the {l}: {m}", label, ex.Message);
            return null;
        }
    }

    private static DateTime? ParseUtc(string? value) =>
        DateTime.TryParse(value, null, System.Globalization.DateTimeStyles.AdjustToUniversal, out var parsed)
            ? DateTime.SpecifyKind(parsed, DateTimeKind.Utc)
            : null;

    private static string? Short(string? sha) => string.IsNullOrWhiteSpace(sha) ? null : sha[..Math.Min(7, sha.Length)];

    private sealed class UpdateStateFile
    {
        public string? LastRunUtc { get; set; }
        public string? Result { get; set; }
        public string? FromSha { get; set; }
        public string? ToSha { get; set; }
        public string? FailedSha { get; set; }
        public string? Reason { get; set; }
    }

    private sealed class BuildInfoFile
    {
        public string? Sha { get; set; }
        public string? BuiltAtUtc { get; set; }
        public string? Source { get; set; }
    }
}
