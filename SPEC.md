# Telegram Media Downloader Bot specification

| Implemented behavior | Acceptance |
|---|---|
| Resolve supported TikTok, Instagram, Pinterest and X links and deliver photos/videos, including mixed albums. | Mock representative links and delivery; groups contain at most ten items and user errors do not disclose secrets. |
| Restrict use by Telegram ID/username; allow one active request per user. | Empty allowlist blocks startup; overlapping request is rejected without blocking another authorized user. |
| Isolate request files and expose optional hosting health checks. | Request files are cleaned on success/failure; stale cleanup targets only marked request folders; health endpoint responds when configured. |
| Receive updates by webhook on Render (`RENDER_EXTERNAL_URL`), by polling elsewhere. | Webhook requests without the secret token get 401; the webhook stays registered on shutdown so a message can wake the service. |

Availability depends on sites, yt-dlp and Telegram limits. Hosting pings do not guarantee that an instance remains awake.
