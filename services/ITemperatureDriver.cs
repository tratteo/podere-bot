internal record TemperatureReading
{
    /// <summary>Sentinel for a report that carries an error instead of a value.</summary>
    public const float ErrorCelsius = -127f;

    public required float Temperature { get; init; }

    /// <summary>Relative humidity in percent, from a sensor that measures it (AM2301B); null otherwise.</summary>
    public float? Humidity { get; init; }

    public required DateTime Timestamp { get; init; }

    public required string Id { get; init; }

    /// <summary>Board that sent the reading, when it says so; groups the reports of one board.</summary>
    public string? BoardId { get; init; }

    /// <summary>Sensor model the board reports, such as ds18b20 or am2301b; null from older firmware.</summary>
    public string? Sensor { get; init; }
    public required string Location { get; init; }
    public bool Informational { get; init; }

    /// <summary>Null for a normal reading; a short code such as sensor_missing for a failure.</summary>
    public string? Status { get; init; }
    public string? Error { get; init; }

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

internal static class ExternalReadings
{
    /// <summary>
    /// Stores a report, keyed by sensor id. A board that cannot find its probe reports under its own
    /// MAC, a different id from its readings: when either report is an error, the new report of a
    /// board replaces the others, so a recovered probe clears the error instead of leaving it behind.
    /// </summary>
    public static void Store(Dictionary<string, TemperatureReading> readings, TemperatureReading reading)
    {
        if (!string.IsNullOrWhiteSpace(reading.BoardId))
        {
            var superseded = readings
                .Values.Where(r =>
                    r.Id != reading.Id
                    && string.Equals(r.BoardId, reading.BoardId, StringComparison.OrdinalIgnoreCase)
                    && (r.HasError || reading.HasError)
                )
                .Select(r => r.Id)
                .ToList();
            foreach (var id in superseded)
                readings.Remove(id);
        }
        readings[reading.Id] = reading;
    }

    /// <summary>
    /// Indoor relative humidity: the average of the given readings that carry one and count for the
    /// house (not informational, not an error). Null when none does. Display only, never used by the
    /// heating.
    /// </summary>
    public static double? IndoorHumidity(IEnumerable<TemperatureReading> readings)
    {
        var values = readings
            .Where(r => !r.Informational && !r.HasError)
            .Select(r => r.Humidity)
            .OfType<float>()
            .Select(h => (double)h)
            .ToList();
        return values.Count > 0 ? Math.Round(values.Average(), 1, MidpointRounding.AwayFromZero) : null;
    }
}

internal interface ITemperatureDriver
{
    public Task<float?> GetLocalTemperature(CancellationToken? token = null);
    public Task<LocalTemperatureProbe> ProbeLocalTemperature(CancellationToken? token = null);
    public List<TemperatureReading> GetExternalTemperatureReadings(TimeSpan? tolerance = null);
    public void PostTemperatureReading(TemperatureReading reading);
}
