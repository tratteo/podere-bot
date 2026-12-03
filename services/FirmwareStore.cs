using System.Security.Cryptography;
using System.Text.Json;

namespace PodereBot.Services;

/// <summary>The sensor firmware published on the Pi, checked against its own manifest.</summary>
internal sealed record FirmwareRelease
{
    public required int Build { get; init; }
    public string? Commit { get; init; }
    public required long Size { get; init; }
    public required string Sha256 { get; init; }
    public DateTime? PublishedAtUtc { get; init; }
    public required string BinaryPath { get; init; }
}

/// <summary>What a sensor needs to download and verify an update; sent back in the reading response.</summary>
internal sealed record OtaOffer
{
    public required int Build { get; init; }
    public required long Size { get; init; }
    public required string Sha256 { get; init; }
    public required string Path { get; init; }
}

/// <summary>
/// Serves the ESP32 sensor firmware from <c>firmware/esp32</c> in the content root. The publish script
/// writes <c>firmware.bin</c> and then <c>firmware.json</c>; a release is offered only when the binary
/// on disk matches the size and SHA-256 in the manifest, so a half-copied file is never handed out.
/// </summary>
internal sealed class FirmwareStore
{
    public const string DownloadPath = "/api/firmware/esp32/firmware.bin";
    public const string BinaryName = "firmware.bin";
    public const string ManifestName = "firmware.json";

    private static readonly JsonSerializerOptions jsonOptions = new() { PropertyNameCaseInsensitive = true };

    private readonly ILogger<FirmwareStore> logger;
    private readonly object sync = new();
    private (DateTime Manifest, DateTime Binary, long Length)? cacheKey;
    private FirmwareRelease? cached;

    public FirmwareStore(IHostEnvironment environment, ILogger<FirmwareStore> logger)
    {
        this.logger = logger;
        Directory = Path.Join(environment.ContentRootPath, "firmware", "esp32");
    }

    public string Directory { get; }

    public FirmwareRelease? Current()
    {
        var manifestPath = Path.Join(Directory, ManifestName);
        var binaryPath = Path.Join(Directory, BinaryName);
        if (!File.Exists(manifestPath) || !File.Exists(binaryPath))
            return null;

        var binary = new FileInfo(binaryPath);
        var key = (File.GetLastWriteTimeUtc(manifestPath), binary.LastWriteTimeUtc, binary.Length);
        lock (sync)
        {
            if (cacheKey == key)
                return cached;

            cached = Load(manifestPath, binaryPath);
            cacheKey = key;
            return cached;
        }
    }

    public OtaOffer? OfferFor(int? runningBuild, int? rejectedBuild) => Offer(Current(), runningBuild, rejectedBuild);

    /// <summary>
    /// A board is offered the release only when it reports its build, runs an older one, and did not
    /// already roll back from this exact build. A board that does not report a build predates OTA.
    /// </summary>
    internal static OtaOffer? Offer(FirmwareRelease? release, int? runningBuild, int? rejectedBuild)
    {
        if (release == null || runningBuild is not > 0)
            return null;
        if (release.Build <= runningBuild.Value || release.Build == rejectedBuild)
            return null;

        return new OtaOffer
        {
            Build = release.Build,
            Size = release.Size,
            Sha256 = release.Sha256,
            Path = DownloadPath,
        };
    }

    private FirmwareRelease? Load(string manifestPath, string binaryPath)
    {
        Manifest? manifest;
        try
        {
            manifest = JsonSerializer.Deserialize<Manifest>(File.ReadAllText(manifestPath), jsonOptions);
        }
        catch (Exception ex)
        {
            logger.LogWarning("firmware manifest unreadable: {m}", ex.Message);
            return null;
        }

        if (manifest is not { Build: > 0 } || string.IsNullOrWhiteSpace(manifest.Sha256))
        {
            logger.LogWarning("firmware manifest without a build or a sha256, not offered");
            return null;
        }

        string actual;
        long length;
        try
        {
            using var stream = File.OpenRead(binaryPath);
            length = stream.Length;
            actual = Convert.ToHexStringLower(SHA256.HashData(stream));
        }
        catch (Exception ex)
        {
            logger.LogWarning("firmware binary unreadable: {m}", ex.Message);
            return null;
        }

        var expected = manifest.Sha256.Trim().ToLowerInvariant();
        if (actual != expected || (manifest.Size is > 0 && manifest.Size != length))
        {
            logger.LogWarning(
                "firmware build {b} does not match its manifest (size {s}/{e}), not offered",
                manifest.Build,
                length,
                manifest.Size
            );
            return null;
        }

        logger.LogInformation("firmware build {b} ({c}) ready, {s} bytes", manifest.Build, manifest.Commit, length);
        return new FirmwareRelease
        {
            Build = manifest.Build,
            Commit = manifest.Commit,
            Size = length,
            Sha256 = actual,
            PublishedAtUtc = manifest.PublishedAtUtc,
            BinaryPath = binaryPath,
        };
    }

    private sealed record Manifest
    {
        public int Build { get; init; }
        public string? Commit { get; init; }
        public string? Sha256 { get; init; }
        public long? Size { get; init; }
        public DateTime? PublishedAtUtc { get; init; }
    }
}
