internal record TemperatureReading
{
    /// <summary>Sentinel for a report that carries an error instead of a value.</summary>
    public const float ErrorCelsius = -127f;

    public required float Temperature { get; init; }

    public required DateTime Timestamp { get; init; }

    public required string Id { get; init; }
    public required string Location { get; init; }
    public bool Informational { get; init; }

    /// <summary>Null for a normal reading; a short code such as sensor_missing for a failure.</summary>
    public string? Status { get; init; }
    public string? Error { get; init; }

    /// <summary>Firmware build of the board that sent the reading; null for the local probe and old firmware.</summary>
    public int? Firmware { get; init; }

    public bool HasError => !string.IsNullOrWhiteSpace(Status);
}

internal enum LocalTemperatureStatus
{
    Ok,
    DevicesRootMissing,
    BusMasterMissing,
    NoSensors,
    CrcError,
    ParseError,
    ReadError,
}

internal sealed record LocalTemperatureProbe
{
    public required LocalTemperatureStatus Status { get; init; }
    public float? Temperature { get; init; }
    public DateTime? LastSuccessUtc { get; init; }
    public int ConsecutiveFailures { get; init; }
    public bool DevicesRootExists { get; init; }
    public bool BusMasterPresent { get; init; }
    public bool? OverlayConfigured { get; init; }
    public IReadOnlyList<string> Sensors { get; init; } = [];
    public bool? CrcValid { get; init; }
    public string? KernelHint { get; init; }
    public string? Error { get; init; }
}

internal interface ITemperatureDriver
{
    public Task<float?> GetLocalTemperature(CancellationToken? token = null);
    public Task<LocalTemperatureProbe> ProbeLocalTemperature(CancellationToken? token = null);
    public List<TemperatureReading> GetExternalTemperatureReadings(TimeSpan? tolerance = null);
    public void PostTemperatureReading(TemperatureReading reading);
}
