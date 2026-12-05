using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.Logging.Abstractions;
using PodereBot.Services;
using PodereBot.Services.Panel;
using Xunit;

namespace PodereBot.Tests;

public sealed class HeatingControlServiceTests : IDisposable
{
    private readonly string directory = Path.Join(Path.GetTempPath(), $"poderebot-heating-{Guid.NewGuid():N}");
    private readonly Database db;
    private readonly HeatingControlService service;

    public HeatingControlServiceTests()
    {
        Directory.CreateDirectory(directory);
        var configuration = new ConfigurationBuilder()
            .AddInMemoryCollection(new Dictionary<string, string?> { ["Pins:Heating"] = "18", ["Heating:TempSensorsToleranceSeconds"] = "60" })
            .Build();
        var environment = new TestEnvironment { ContentRootPath = directory };
        db = new Database(environment, NullLogger<Database>.Instance);
        var temperature = new MockTemperatureDriver(db);
        var driver = new HeatingDriver(NullLogger<HeatingDriver>.Instance, new MockPinDriver(NullLogger<MockPinDriver>.Instance), configuration, temperature, db);
        service = new HeatingControlService(driver, db, NullLogger<HeatingControlService>.Instance);
    }

    public void Dispose()
    {
        try
        {
            Directory.Delete(directory, true);
        }
        catch (IOException)
        {
            // Temp folder.
        }
    }

    [Fact]
    public void ProgramIsSavedWithHoursMinutesAndTemperature()
    {
        service.SetProgram([new HeatingIntervalInput(6, 30, 9, 0, 20.5)]);

        var program = db.Data.HeatingProgram;
        Assert.NotNull(program);
        var interval = Assert.Single(program!.Intervals);
        Assert.Equal(6, interval.HoursFrom);
        Assert.Equal(30, interval.MinutesFrom);
        Assert.Equal(9, interval.HoursTo);
        Assert.Equal(20.5, interval.Temperature, 3);
    }

    [Fact]
    public void OverlappingIntervalsAreRefused()
    {
        var error = Assert.Throws<PanelValidationException>(() =>
            service.SetProgram([
                new HeatingIntervalInput(6, 0, 9, 0, 20),
                new HeatingIntervalInput(8, 0, 10, 0, 21),
            ])
        );

        Assert.Contains("sovrapp", error.Message);
        Assert.Null(db.Data.HeatingProgram);
    }

    [Fact]
    public void IntervalMustStartBeforeItEnds()
    {
        Assert.Throws<PanelValidationException>(() =>
            service.SetProgram([new HeatingIntervalInput(10, 0, 9, 0, 20)])
        );
    }

    [Fact]
    public void TemperatureMustStayInRange()
    {
        Assert.Throws<PanelValidationException>(() =>
            service.SetProgram([new HeatingIntervalInput(6, 0, 9, 0, 40)])
        );
    }

    [Fact]
    public void ClearingTheProgramRemovesIt()
    {
        service.SetProgram([new HeatingIntervalInput(6, 0, 9, 0, 20)]);
        service.ClearProgram();

        Assert.Null(db.Data.HeatingProgram);
    }

    [Fact]
    public void ManualBoilerSwitchIsRefusedInsideAnActiveInterval()
    {
        service.SetProgram([new HeatingIntervalInput(0, 0, 23, 59, 20)]);

        var error = Assert.Throws<PanelValidationException>(() => service.SetBoiler(true));
        Assert.Contains("Programma in corso", error.Message);
        Assert.False(db.Data.ManualHeatingActive);
    }

    [Fact]
    public void ManualBoilerSwitchWorksWhenTheProgramIsSuspended()
    {
        service.SetProgram([new HeatingIntervalInput(0, 0, 23, 59, 20)]);
        service.SetSuspended(true);

        service.SetBoiler(true);

        Assert.True(db.Data.ManualHeatingActive);
    }

    [Fact]
    public void TimedSwitchTurnsTheBoilerOnWithADeadline()
    {
        var before = DateTime.UtcNow.AddMinutes(60);

        var until = service.SetBoilerFor(60);

        Assert.True(until >= before && until <= DateTime.UtcNow.AddMinutes(60));
        Assert.Equal(until, db.Data.ManualHeatingUntilUtc);
        Assert.True(db.Data.ManualHeatingActive);
        Assert.True(db.Data.BoilerActive);
        Assert.True(db.Data.IsManuallyOn(DateTime.UtcNow));
    }

    [Fact]
    public void TimedSwitchIsRefusedInsideAnActiveInterval()
    {
        service.SetProgram([new HeatingIntervalInput(0, 0, 23, 59, 20)]);

        var error = Assert.Throws<PanelValidationException>(() => service.SetBoilerFor(60));

        Assert.Contains("Programma in corso", error.Message);
        Assert.Null(db.Data.ManualHeatingUntilUtc);
        Assert.False(db.Data.BoilerActive);
    }

    [Fact]
    public void IndefiniteSwitchOnIsRefusedWhileTheTimedSwitchRuns()
    {
        service.SetBoilerFor(60);

        var error = Assert.Throws<PanelValidationException>(() => service.SetBoiler(true));

        Assert.Contains("Accensione a tempo", error.Message);
    }

    [Fact]
    public void SwitchingOffClearsTheTimedSwitch()
    {
        service.SetBoilerFor(60);

        service.SetBoiler(false);

        Assert.Null(db.Data.ManualHeatingUntilUtc);
        Assert.False(db.Data.ManualHeatingActive);
        Assert.False(db.Data.BoilerActive);
    }

    [Fact]
    public void ASecondTimedSwitchRestartsTheDeadline()
    {
        var first = service.SetBoilerFor(60);
        var second = service.SetBoilerFor(120);

        Assert.True(second > first.AddMinutes(50));
        Assert.Equal(second, db.Data.ManualHeatingUntilUtc);
    }

    [Fact]
    public void TimedSwitchDurationIsValidated()
    {
        Assert.Throws<PanelValidationException>(() => service.SetBoilerFor(10));
        Assert.Throws<PanelValidationException>(() => service.SetBoilerFor(300));
    }

    [Fact]
    public void SuspendingTheProgramKeepsATimedSwitchRunning()
    {
        service.SetProgram([new HeatingIntervalInput(0, 0, 0, 1, 20)]);
        service.SetSuspended(true);

        var until = service.SetBoilerFor(60);

        Assert.True(db.Data.BoilerActive);
        Assert.Equal(until, db.Data.ManualHeatingUntilUtc);
    }

    private sealed class TestEnvironment : Microsoft.Extensions.Hosting.IHostEnvironment
    {
        public string EnvironmentName { get; set; } = "Test";
        public string ApplicationName { get; set; } = "PodereBot.Tests";
        public string ContentRootPath { get; set; } = "";
        public Microsoft.Extensions.FileProviders.IFileProvider ContentRootFileProvider { get; set; } =
            new Microsoft.Extensions.FileProviders.NullFileProvider();
    }
}
