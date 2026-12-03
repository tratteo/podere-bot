using System.Security.Cryptography;
using System.Text.Json;
using Microsoft.Extensions.Logging.Abstractions;
using PodereBot.Services;
using Xunit;

namespace PodereBot.Tests;

public sealed class FirmwareTests : IDisposable
{
    private readonly string directory = Path.Join(Path.GetTempPath(), $"poderebot-firmware-{Guid.NewGuid():N}");
    private readonly FirmwareStore store;

    public FirmwareTests()
    {
        Directory.CreateDirectory(directory);
        store = new FirmwareStore(new TestEnvironment { ContentRootPath = directory }, NullLogger<FirmwareStore>.Instance);
        Directory.CreateDirectory(store.Directory);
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
    public void NoReleaseWhenNothingIsPublished()
    {
        Assert.Null(store.Current());
        Assert.Null(store.OfferFor(3, null));
    }

    [Fact]
    public void MatchingBinaryIsOfferedToAnOlderBoard()
    {
        var sha = Publish(12, [0xE9, 1, 2, 3, 4]);

        var offer = store.OfferFor(11, null);

        Assert.NotNull(offer);
        Assert.Equal(12, offer!.Build);
        Assert.Equal(5, offer.Size);
        Assert.Equal(sha, offer.Sha256);
        Assert.Equal(FirmwareStore.DownloadPath, offer.Path);
    }

    [Fact]
    public void BinaryThatDoesNotMatchTheManifestIsNotOffered()
    {
        Publish(12, [0xE9, 1, 2, 3, 4]);
        File.WriteAllBytes(Path.Join(store.Directory, FirmwareStore.BinaryName), [0xE9, 1, 2]);

        Assert.Null(store.Current());
    }

    [Theory]
    [InlineData(12, null)] // already on the published build
    [InlineData(13, null)] // newer than the published build
    [InlineData(11, 12)] // rolled back from this build
    [InlineData(null, null)] // firmware that predates OTA
    public void ReleaseIsNotOffered(int? running, int? rejected)
    {
        var release = new FirmwareRelease
        {
            Build = 12,
            Size = 10,
            Sha256 = new string('a', 64),
            BinaryPath = "firmware.bin",
        };

        Assert.Null(FirmwareStore.Offer(release, running, rejected));
    }

    [Fact]
    public void RollbackFromAnOlderBuildDoesNotBlockANewOne()
    {
        var release = new FirmwareRelease
        {
            Build = 13,
            Size = 10,
            Sha256 = new string('a', 64),
            BinaryPath = "firmware.bin",
        };

        Assert.NotNull(FirmwareStore.Offer(release, 11, 12));
    }

    [Fact]
    public void FirstReportIsABaseline()
    {
        var (next, messages) = SensorFirmwareTracker.Evaluate(null, "Camera Trat", 11, null);

        Assert.Empty(messages);
        Assert.Equal(11, next.Build);
    }

    [Fact]
    public void NewerBuildAnnouncesTheCompletedUpdate()
    {
        var previous = new SensorFirmwareState { Build = 11, Location = "Camera Trat" };

        var (next, messages) = SensorFirmwareTracker.Evaluate(previous, "Camera Trat", 12, null);

        var message = Assert.Single(messages);
        Assert.Contains("Camera Trat", message);
        Assert.Contains("<b>12</b>", message);
        Assert.Equal(12, next.Build);
    }

    [Fact]
    public void SameBuildIsSilent()
    {
        var previous = new SensorFirmwareState { Build = 12, Location = "Camera Trat" };

        var (next, messages) = SensorFirmwareTracker.Evaluate(previous, "Camera Trat", 12, null);

        Assert.Empty(messages);
        Assert.Equal(previous, next);
    }

    [Fact]
    public void RollbackIsAnnouncedOnce()
    {
        var previous = new SensorFirmwareState { Build = 12, Location = "Camera Trat" };

        var (afterRollback, first) = SensorFirmwareTracker.Evaluate(previous, "Camera Trat", 11, 12);
        var (_, second) = SensorFirmwareTracker.Evaluate(afterRollback, "Camera Trat", 11, 12);

        var message = Assert.Single(first);
        Assert.Contains("<b>12</b>", message);
        Assert.Contains("<b>11</b>", message);
        Assert.Empty(second);
    }

    [Fact]
    public void SensorFirmwareSurvivesTheDatabaseRoundTrip()
    {
        var schema = new DatabaseSchema();
        schema.SensorFirmware["AA:BB"] = new SensorFirmwareState { Build = 12, Location = "Camera Trat", RejectedBuild = 13 };

        var again = JsonSerializer.Deserialize<DatabaseSchema>(JsonSerializer.Serialize(schema.Clone()))!;

        Assert.Equal(schema.SensorFirmware["AA:BB"], again.SensorFirmware["AA:BB"]);
    }

    private string Publish(int build, byte[] binary)
    {
        File.WriteAllBytes(Path.Join(store.Directory, FirmwareStore.BinaryName), binary);
        var sha = Convert.ToHexStringLower(SHA256.HashData(binary));
        File.WriteAllText(
            Path.Join(store.Directory, FirmwareStore.ManifestName),
            JsonSerializer.Serialize(
                new
                {
                    build,
                    commit = "abc1234",
                    size = binary.Length,
                    sha256 = sha.ToUpperInvariant(),
                }
            )
        );
        return sha;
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
