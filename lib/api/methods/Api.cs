using System.ComponentModel.DataAnnotations;
using System.Diagnostics;
using Microsoft.AspNetCore.Http.HttpResults;
using PodereBot.Services;

namespace PodereBot.Lib.Api;

internal record GetStatusResponse
{
    public TimeSpan RunningTime { get; init; }
    public long MemoryKB { get; init; }
}

internal record PostTemperatureBody
{
    /// <summary>Null is allowed only together with a status, for a sensor error report.</summary>
    public float? Temperature { get; init; }

    /// <summary>Relative humidity in percent, only from a sensor that measures it. Outside 0-100 it is dropped.</summary>
    public float? Humidity { get; init; }

    /// <summary>Sensor model, such as ds18b20 or am2301b. Optional: older firmware does not send it.</summary>
    public string? Sensor { get; init; }

    /// <summary>Unix seconds. Optional: a sensor without NTP falls back to the server clock.</summary>
    public long? Timestamp { get; init; }

    [Required]
    public string? SensorId { get; init; }
    public string? BoardId { get; init; }

    [Required]
    public string? Location { get; init; }
    public string? Com { get; init; }

    public bool Informational { get; init; }

    /// <summary>Short error code when the sensor cannot produce a value, e.g. sensor_missing.</summary>
    public string? Status { get; init; }
    public string? Error { get; init; }
}

/// <summary>A sensor board asking whether a newer firmware is published. Independent from the readings.</summary>
internal record FirmwareCheckBody
{
    [Required]
    public string? BoardId { get; init; }

    /// <summary>Name used in the notifications; the board id when missing.</summary>
    public string? Location { get; init; }

    /// <summary>Firmware build running on the board.</summary>
    [Required]
    public int? Firmware { get; init; }

    /// <summary>Build the board rolled back from after a failed update, so it is not offered again.</summary>
    public int? OtaRejected { get; init; }
}

internal record FirmwareCheckResponse
{
    /// <summary>Null unless a newer firmware is published for this board.</summary>
    public OtaOffer? Ota { get; init; }
}

internal record FirmwareManifestDto
{
    public int Build { get; init; }
    public string? Commit { get; init; }
    public long Size { get; init; }
    public string Sha256 { get; init; } = "";
    public DateTime? PublishedAtUtc { get; init; }
}

internal record TemperatureDto
{
    public required string Id { get; init; }
    public required string Location { get; init; }
    public double? Temperature { get; init; }
    public double? Humidity { get; init; }
    public string? Sensor { get; init; }
    public required DateTime Timestamp { get; init; }
    public bool Informational { get; init; }
    public string? Status { get; init; }
    public string? Error { get; init; }
}

internal record GetTemperaturesResponse
{
    public double? Local { get; init; }
    public string LocalStatus { get; init; } = "";
    public double? Operational { get; init; }

    /// <summary>Average relative humidity of the house sensors that measure it; display only.</summary>
    public double? Humidity { get; init; }
    public IReadOnlyList<TemperatureDto> External { get; init; } = [];
}

internal record HeatingIntervalDto
{
    public int HoursFrom { get; init; }
    public int MinutesFrom { get; init; }
    public int HoursTo { get; init; }
    public int MinutesTo { get; init; }
    public double Temperature { get; init; }
}

internal record GetHeatingResponse
{
    public double? Temperature { get; init; }
    public bool BoilerActive { get; init; }
    public bool ManualHeatingActive { get; init; }

    /// <summary>When the timed manual switch ends; null when manual control has no deadline.</summary>
    public DateTime? ManualHeatingUntilUtc { get; init; }
    public bool ProgramSuspended { get; init; }
    public bool HasProgram { get; init; }
    public IReadOnlyList<HeatingIntervalDto> Intervals { get; init; } = [];
    public bool AntifreezeEnabled { get; init; }
    public double AntifreezeThresholdCelsius { get; init; }
}

internal record GetGatesResponse
{
    public DateTime? AccessExpiresAt { get; init; }
    public bool AccessOpen { get; init; }
    public IReadOnlyList<long> AccessUsers { get; init; } = [];
    public int RateLimitMaxOpenings { get; init; }
    public int RateLimitWindowMinutes { get; init; }
}

internal record GetHealthResponse
{
    public bool Ok { get; init; }
    public bool CoreOk { get; init; }
    public bool TelegramOk { get; init; }
    public bool DatabaseOk { get; init; }
    public string? Throttled { get; init; }
    public double? CpuTemperatureCelsius { get; init; }
}

internal class Api : IEndpoint
{
    public static async Task<Results<Ok, BadRequest>> PostTemperature(
        PostTemperatureBody body,
        ILogger<Program> logger,
        ITemperatureDriver temperatureDriver
    )
    {
        var status = string.IsNullOrWhiteSpace(body.Status) ? null : body.Status.Trim();
        if (body.Temperature == null && status == null)
        {
            logger.LogWarning("temperature report without a value or status from {s}", body.SensorId);
            return TypedResults.BadRequest();
        }

        var humidity = status == null ? body.Humidity : null;
        if (humidity is float h && (!float.IsFinite(h) || h < 0 || h > 100))
        {
            logger.LogWarning("humidity {h} out of range from {s}, ignored", body.Humidity, body.SensorId);
            humidity = null;
        }
        var sensor = string.IsNullOrWhiteSpace(body.Sensor) ? null : body.Sensor.Trim().ToLowerInvariant();
        if (sensor is { Length: > 32 })
            sensor = sensor[..32];

        temperatureDriver.PostTemperatureReading(
            new TemperatureReading()
            {
                Id = body.SensorId ?? "",
                BoardId = string.IsNullOrWhiteSpace(body.BoardId) ? null : body.BoardId.Trim(),
                Sensor = sensor,
                Humidity = humidity,
                Temperature = body.Temperature ?? TemperatureReading.ErrorCelsius,
                Timestamp = body.Timestamp is > 0
                    ? DateTime.UnixEpoch.AddSeconds(body.Timestamp.Value)
                    : DateTime.UtcNow,
                Location = body.Location!,
                Informational = body.Informational || status != null,
                Status = status,
                Error = status == null ? null : string.IsNullOrWhiteSpace(body.Error) ? status : body.Error.Trim(),
            }
        );

        await Task.CompletedTask;
        return TypedResults.Ok();
    }

    public static Ok<FirmwareCheckResponse> CheckFirmware(
        FirmwareCheckBody body,
        ILogger<Program> logger,
        FirmwareStore firmware,
        SensorFirmwareTracker firmwareTracker
    )
    {
        var boardId = body.BoardId!.Trim();
        var location = string.IsNullOrWhiteSpace(body.Location) ? boardId : body.Location.Trim();
        firmwareTracker.Observe(boardId, location, body.Firmware, body.OtaRejected);

        var offer = firmware.OfferFor(body.Firmware, body.OtaRejected);
        if (offer != null)
            logger.LogInformation(
                "offering firmware build {b} to {board} (running {r})",
                offer.Build,
                boardId,
                body.Firmware
            );

        return TypedResults.Ok(new FirmwareCheckResponse { Ota = offer });
    }

    public static IResult GetFirmware(FirmwareStore firmware)
    {
        var release = firmware.Current();
        if (release == null)
            return TypedResults.NotFound();

        return TypedResults.Ok(
            new FirmwareManifestDto
            {
                Build = release.Build,
                Commit = release.Commit,
                Size = release.Size,
                Sha256 = release.Sha256,
                PublishedAtUtc = release.PublishedAtUtc,
            }
        );
    }

    public static IResult GetFirmwareBinary(FirmwareStore firmware)
    {
        var release = firmware.Current();
        if (release == null)
            return TypedResults.NotFound();

        return TypedResults.PhysicalFile(release.BinaryPath, "application/octet-stream", FirmwareStore.BinaryName);
    }

    public static async Task<Results<Ok<GetStatusResponse>, BadRequest>> GetStatus(ILogger<Program> logger)
    {
        await Task.CompletedTask;
        Process currentProc = Process.GetCurrentProcess();
        var runningTime = DateTime.Now - currentProc.StartTime;
        var memory = currentProc.PrivateMemorySize64 / 1024;
        return TypedResults.Ok(new GetStatusResponse() { MemoryKB = memory, RunningTime = runningTime });
    }

    public static IResult GetHealth(HealthService health)
    {
        var report = health.Check();
        var body = new GetHealthResponse
        {
            Ok = report.Ok,
            CoreOk = report.CoreOk,
            TelegramOk = report.TelegramOk,
            DatabaseOk = report.DatabaseOk,
            Throttled = report.Throttled,
            CpuTemperatureCelsius = report.CpuTemperatureCelsius,
        };
        return TypedResults.Json(body, statusCode: report.Ok ? StatusCodes.Status200OK : StatusCodes.Status503ServiceUnavailable);
    }

    public static async Task<Ok<GetTemperaturesResponse>> GetTemperatures(ITemperatureDriver temperatureDriver)
    {
        var probe = await temperatureDriver.ProbeLocalTemperature();
        var readings = temperatureDriver.GetExternalTemperatureReadings();

        var operational = readings
            .Where(r => !r.Informational && !r.HasError)
            .Select(r => (double)r.Temperature)
            .ToList();
        if (probe.Temperature.HasValue)
            operational.Add(probe.Temperature.Value);

        return TypedResults.Ok(
            new GetTemperaturesResponse
            {
                Local = probe.Temperature,
                LocalStatus = probe.Status.ToString(),
                Operational = operational.Count > 0 ? operational.Average() : null,
                Humidity = ExternalReadings.IndoorHumidity(readings),
                External = readings
                    .Select(r => new TemperatureDto
                    {
                        Id = r.Id,
                        Location = r.Location,
                        Temperature = r.HasError ? null : r.Temperature,
                        Humidity = r.HasError ? null : r.Humidity,
                        Sensor = r.Sensor,
                        Timestamp = r.Timestamp,
                        Informational = r.Informational,
                        Status = r.Status,
                        Error = r.Error,
                    })
                    .ToList(),
            }
        );
    }

    public static async Task<Ok<GetHeatingResponse>> GetHeating(
        HeatingDriver heatingDriver,
        Database db,
        IConfiguration configuration
    )
    {
        var options = OptionsReader.ReadAntifreeze(configuration);
        var data = db.Data;
        var program = data.HeatingProgram;

        return TypedResults.Ok(
            new GetHeatingResponse
            {
                Temperature = await heatingDriver.GetOperationalTemperature(),
                BoilerActive = heatingDriver.IsBoilerActive(),
                ManualHeatingActive = data.IsManuallyOn(DateTime.UtcNow),
                ManualHeatingUntilUtc = data.ManualHeatingUntilUtc,
                ProgramSuspended = program?.IsSuspended ?? false,
                HasProgram = program != null,
                Intervals =
                    program?.Intervals
                        .Select(i => new HeatingIntervalDto
                        {
                            HoursFrom = i.HoursFrom,
                            MinutesFrom = i.MinutesFrom,
                            HoursTo = i.HoursTo,
                            MinutesTo = i.MinutesTo,
                            Temperature = i.Temperature,
                        })
                        .ToList()
                    ?? [],
                AntifreezeEnabled = options.Enabled,
                AntifreezeThresholdCelsius = options.ThresholdCelsius,
            }
        );
    }

    public static Ok<GetGatesResponse> GetGates(Database db, GateAccessService gateAccess)
    {
        var data = db.Data;
        var expiration = data.GatesOpenAccessExpirationDate;
        return TypedResults.Ok(
            new GetGatesResponse
            {
                AccessExpiresAt = expiration,
                AccessOpen = GateAccessPolicy.IsOpen(expiration, DateTime.Now),
                AccessUsers = data.GateAccessUsers,
                RateLimitMaxOpenings = gateAccess.Options.MaxOpenings,
                RateLimitWindowMinutes = gateAccess.Options.WindowMinutes,
            }
        );
    }

    public void MapEndpoint(WebApplication app)
    {
        var group = app.MapGroup("api");
        group
            .MapPost("/temperature", PostTemperature)
            .WithName("temperature")
            .WithDescription("Post a temperature sensor reading")
            .Validate<PostTemperatureBody>();

        group.MapGet("/status", GetStatus).WithName("status").WithDescription("Ping the status of the application");

        group
            .MapGet("/health", GetHealth)
            .WithName("health")
            .WithDescription("Deep health check: Telegram connection and database writability");

        group
            .MapGet("/temperatures", GetTemperatures)
            .WithName("temperatures")
            .WithDescription("Local probe and external temperature readings");

        group.MapGet("/heating", GetHeating).WithName("heating").WithDescription("Heating state and program");

        group.MapGet("/gates", GetGates).WithName("gates").WithDescription("Gate access window and rate limit");

        group
            .MapPost("/firmware/esp32/check", CheckFirmware)
            .WithName("firmware-check")
            .WithDescription("A sensor board reports its build and gets an update offer when a newer one is published")
            .Validate<FirmwareCheckBody>();

        group
            .MapGet("/firmware/esp32", GetFirmware)
            .WithName("firmware")
            .WithDescription("Manifest of the sensor firmware published for OTA updates");

        group
            .MapGet("/firmware/esp32/firmware.bin", GetFirmwareBinary)
            .WithName("firmware-binary")
            .WithDescription("Sensor firmware binary, verified against its manifest");
    }
}
