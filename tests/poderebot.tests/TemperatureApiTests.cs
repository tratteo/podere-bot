using Microsoft.AspNetCore.Http.HttpResults;
using Microsoft.Extensions.Logging.Abstractions;
using PodereBot.Lib.Api;
using PodereBot.Services;
using Xunit;

namespace PodereBot.Tests;

public sealed class TemperatureApiTests
{
    private const string Board = "18:55:EA:18:15:AC";

    [Fact]
    public async Task HumidityAndSensorModelAreStored()
    {
        var driver = new RecordingDriver();

        var result = await Post(driver, Body() with { Humidity = 54.3f, Sensor = " AM2301B " });

        Assert.IsType<Ok>(result.Result);
        var reading = Assert.Single(driver.Readings);
        Assert.Equal(54.3f, reading.Humidity);
        Assert.Equal("am2301b", reading.Sensor);
        Assert.Equal(21.5f, reading.Temperature);
    }

    [Theory]
    [InlineData(-1f)]
    [InlineData(100.5f)]
    [InlineData(float.NaN)]
    public async Task HumidityOutOfRangeIsDroppedAndTheTemperatureKept(float humidity)
    {
        var driver = new RecordingDriver();

        await Post(driver, Body() with { Humidity = humidity });

        var reading = Assert.Single(driver.Readings);
        Assert.Null(reading.Humidity);
        Assert.Equal(21.5f, reading.Temperature);
    }

    [Fact]
    public async Task ReadingWithoutHumidityStaysAsBefore()
    {
        var driver = new RecordingDriver();

        await Post(driver, Body());

        var reading = Assert.Single(driver.Readings);
        Assert.Null(reading.Humidity);
        Assert.Null(reading.Sensor);
    }

    [Fact]
    public async Task ErrorReportNeverCarriesHumidity()
    {
        var driver = new RecordingDriver();

        await Post(driver, Body() with { Temperature = null, Humidity = 50f, Status = "read_error", Error = "CRC AM2301B non valido" });

        var reading = Assert.Single(driver.Readings);
        Assert.True(reading.HasError);
        Assert.Null(reading.Humidity);
    }

    private static Task<Results<Ok, BadRequest>> Post(RecordingDriver driver, PostTemperatureBody body) =>
        Api.PostTemperature(body, NullLogger<Program>.Instance, driver);

    private static PostTemperatureBody Body() =>
        new()
        {
            Temperature = 21.5f,
            SensorId = Board,
            BoardId = Board,
            Location = "Cantina",
            Timestamp = 1_780_000_000,
        };

    private sealed class RecordingDriver : ITemperatureDriver
    {
        public List<TemperatureReading> Readings { get; } = [];

        public Task<float?> GetLocalTemperature(CancellationToken? token = null) => Task.FromResult<float?>(null);

        public Task<LocalTemperatureProbe> ProbeLocalTemperature(CancellationToken? token = null) =>
            Task.FromResult(new LocalTemperatureProbe { Status = LocalTemperatureStatus.NoSensors });

        public List<TemperatureReading> GetExternalTemperatureReadings(TimeSpan? tolerance = null) => [.. Readings];

        public void PostTemperatureReading(TemperatureReading reading) => Readings.Add(reading);
    }
}
