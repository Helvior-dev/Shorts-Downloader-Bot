# Progress

- `bot.py` owns updates/health; handlers deliver results; `downloader.py` resolves inputs in isolated temporary directories. Authentication uses an explicit allowlist.
- Decision: webhook when `RENDER_EXTERNAL_URL` is set, polling otherwise. A stopped free Render instance is woken only by inbound HTTP, so polling stayed down after a platform SIGTERM. Self-ping is kept to avoid idle spin-down.
- 36 offline tests pass. Webhook mode and wake-up after a stop are not verified on Render yet.
- Next: deploy, check `Bot is running in webhook mode.` in logs and send one link. Before rolling back to a polling version, call Telegram `deleteWebhook`.
- Open: no overall download timeout (Instaloader sleeps on HTTP 429); `ffprobe` blocks the event loop.
