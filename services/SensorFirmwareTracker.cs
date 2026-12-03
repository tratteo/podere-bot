using System.Net;
using PodereBot.Services.Hosted;

namespace PodereBot.Services;

/// <summary>
/// Remembers the firmware build each sensor board reports and announces, once, a completed update
/// and an update the board rolled back from. The first report of a board is only a baseline.
/// </summary>
internal sealed class SensorFirmwareTracker(Database db, BotHostedService bot, ILogger<SensorFirmwareTracker> logger)
{
    private readonly object sync = new();

    public void Observe(string boardId, string location, int? build, int? rejectedBuild)
    {
        if (string.IsNullOrWhiteSpace(boardId) || build is not > 0)
            return;

        IReadOnlyList<string> messages;
        lock (sync)
        {
            db.Data.SensorFirmware.TryGetValue(boardId, out var previous);
            var (next, pending) = Evaluate(previous, location, build.Value, rejectedBuild);
            messages = pending;
            if (next != previous)
                db.Edit(d => d.SensorFirmware[boardId] = next);
        }

        // The sensor waits for this response: Telegram is reached in the background.
        foreach (var message in messages)
            _ = NotifyAsync(message);
    }

    internal static (SensorFirmwareState Next, IReadOnlyList<string> Messages) Evaluate(
        SensorFirmwareState? previous,
        string location,
        int build,
        int? rejectedBuild
    )
    {
        var rejected = rejectedBuild is > 0 ? rejectedBuild : null;
        var next = new SensorFirmwareState
        {
            Build = build,
            Location = location,
            RejectedBuild = rejected,
        };
        if (previous == null)
            return (next, []);

        var name = WebUtility.HtmlEncode(location);
        var messages = new List<string>();
        if (build > previous.Build)
            messages.Add(
                $"⬆️ Il sensore <b>{name}</b> ha completato l'aggiornamento firmware: ora è alla build <b>{build}</b> (prima {previous.Build})."
            );
        if (rejected != null && rejected != previous.RejectedBuild)
            messages.Add(
                $"↩️ L'aggiornamento del sensore <b>{name}</b> alla build <b>{rejected}</b> non è riuscito: è tornato da solo alla build <b>{build}</b>."
            );
        return (next, messages);
    }

    private async Task NotifyAsync(string message)
    {
        try
        {
            await bot.NotifyTopicAsync(NotificationTopic.Technical, message);
        }
        catch (Exception ex)
        {
            logger.LogWarning("firmware notification failed: {m}", ex.Message);
        }
    }
}
