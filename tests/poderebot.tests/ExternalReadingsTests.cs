using Xunit;

namespace PodereBot.Tests;

public sealed class ExternalReadingsTests
{
    private const string Board = "18:55:EA:18:15:AC";

    [Fact]
    public void ReadingFromTheBoardReplacesItsMissingProbeReport()
    {
        var readings = new Dictionary<string, TemperatureReading>();

        ExternalReadings.Store(readings, Missing());
        ExternalReadings.Store(readings, Reading("288fcf459204021c", 17.4f));

        var only = Assert.Single(readings.Values);
        Assert.Equal("288fcf459204021c", only.Id);
        Assert.False(only.HasError);
    }

    [Fact]
    public void MissingProbeReportReplacesTheBoardReading()
    {
        var readings = new Dictionary<string, TemperatureReading>();

        ExternalReadings.Store(readings, Reading("288fcf459204021c", 17.4f));
        ExternalReadings.Store(readings, Missing());

        var only = Assert.Single(readings.Values);
        Assert.True(only.HasError);
    }

    [Fact]
    public void ReadingsOfOtherBoardsAndOtherProbesStay()
    {
        var readings = new Dictionary<string, TemperatureReading>();

        ExternalReadings.Store(readings, Reading("probe-a", 17f));
        ExternalReadings.Store(readings, Reading("probe-b", 18f));
        ExternalReadings.Store(readings, Reading("probe-c", 19f) with { BoardId = "AA:BB:CC:DD:EE:FF" });

        Assert.Equal(3, readings.Count);
    }

    [Fact]
    public void IndoorHumidityAveragesOnlyTheHouseSensorsThatMeasureIt()
    {
        TemperatureReading[] readings =
        [
            Reading("am-a", 20f) with { Humidity = 50f },
            Reading("am-b", 21f) with { Humidity = 61f },
            Reading("ds", 19f),
            Reading("outside", 5f) with { Humidity = 90f, Informational = true },
            Missing() with { Humidity = 10f },
        ];

        Assert.Equal(55.5, ExternalReadings.IndoorHumidity(readings));
    }

    [Fact]
    public void IndoorHumidityIsNullWithoutHumiditySensors()
    {
        Assert.Null(ExternalReadings.IndoorHumidity([Reading("ds", 19f)]));
    }

    private static TemperatureReading Reading(string id, float temperature) =>
        new()
        {
            Id = id,
            BoardId = Board,
            Location = "Camera Trat",
            Temperature = temperature,
            Timestamp = DateTime.UtcNow,
        };

    private static TemperatureReading Missing() =>
        new()
        {
            Id = Board,
            BoardId = Board,
            Location = "Camera Trat",
            Temperature = TemperatureReading.ErrorCelsius,
            Timestamp = DateTime.UtcNow,
            Informational = true,
            Status = "sensor_missing",
            Error = "DS18B20 non trovato",
        };
}
