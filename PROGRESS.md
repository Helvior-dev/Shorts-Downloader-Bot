# Progress

- `bot.py` owns polling/health; handlers deliver results; `downloader.py` resolves inputs in isolated temporary directories. Authentication uses an explicit allowlist.
- Prior 35 offline tests passed. Live delivery after the latest deployment was not verified; investigate overlapping pollers if Telegram reports a polling conflict.
- Documented current behavior. Next: verify delivery in an isolated bot only with permission.
