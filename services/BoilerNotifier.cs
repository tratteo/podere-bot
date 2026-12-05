using PodereBot.Services.Hosted;

namespace PodereBot.Services;

/// <summary>
/// Announces a boiler switch from the panel or from Telegram and remembers when it did, so the
/// monitor does not send the same change again when it samples the pin a few seconds later.
/// </summary>
internal sealed class BoilerNotifier(BotHostedService bot)
{
    private static readonly TimeSpan DedupWindow = TimeSpan.FromSeconds(90);

    private readonly object gate = new();
    private bool? lastState;
    private DateTime lastUtc = DateTime.MinValue;

    public async Task NotifyAsync(bool on, string? detail = null)
    {
        lock (gate)
        {
            lastState = on;
            lastUtc = DateTime.UtcNow;
        }

        var message = on ? "🔥 <b>Caldaia accesa</b>" : "❄️ <b>Caldaia spenta</b>";
        message += string.IsNullOrWhiteSpace(detail) ? "." : $" {detail}";

        await bot.NotifyTopicAsync(NotificationTopic.Heating, message);
    }

    /// <summary>Announces a timed manual switch with its duration and deadline.</summary>
    public Task NotifyTimedStartAsync(int minutes, DateTime untilUtc) =>
        NotifyAsync(true, $"per <b>{Duration(minutes)}</b>, fino alle <b>{untilUtc.ToLocalTime():HH:mm}</b>.");

    public Task NotifyTimedEndAsync() => NotifyAsync(false, "· fine dell'accensione a tempo.");

    /// <summary>
    /// The timed switch lost to the program. This is not a boiler state change, so it must not
    /// touch the dedup state the monitor reads.
    /// </summary>
    public Task NotifyTimedCancelledAsync() =>
        bot.NotifyTopicAsync(
            NotificationTopic.Heating,
            "🕓 <b>Accensione a tempo annullata</b>: è iniziata una fascia del programma, che gestisce la caldaia."
        );

    /// <summary>True when the same state was announced just now, so the monitor can stay quiet.</summary>
    public bool WasJustNotified(bool on)
    {
        lock (gate)
            return lastState == on && DateTime.UtcNow - lastUtc <= DedupWindow;
    }

    private static string Duration(int minutes) =>
        minutes % 60 == 0 ? $"{minutes / 60} {(minutes == 60 ? "ora" : "ore")}" : $"{minutes} minuti";
}
