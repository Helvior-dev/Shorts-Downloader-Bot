import asyncio
import contextlib
import hashlib
import logging
import os
import signal
import time
import shutil
import tempfile
import glob
from dotenv import load_dotenv

import aiohttp
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand
from aiogram.webhook.aiohttp_server import SimpleRequestHandler

# Load environment variables
load_dotenv()

from handlers import commands, downloader
from downloader import OWNER_MARKER

BOT_TOKEN = os.getenv("BOT_TOKEN")
WEBHOOK_PATH = "/webhook"

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)
logger = logging.getLogger(__name__)

async def clean_temp_directories_task():
    """Clean stale downloads without deleting another active instance's files at startup."""
    while True:
        try:
            temp_dir = tempfile.gettempdir()
            pattern = os.path.join(temp_dir, "tg_bot_vids_*")
            orphaned = glob.glob(pattern)
            for folder in orphaned:
                try:
                    if (os.path.isdir(folder) and not os.path.islink(folder)
                            and os.path.isfile(os.path.join(folder, OWNER_MARKER))
                            and os.path.getmtime(folder) < time.time() - 86400):
                        shutil.rmtree(folder)
                        logger.info(f"Cleaned up orphaned temp directory: {folder}")
                except Exception as e:
                    logger.warning(f"Failed to remove {folder}: {e}")
        except Exception as e:
            logger.error(f"Error in temp cleanup task: {e}")
        await asyncio.sleep(1800)

async def self_pinger_task() -> None:
    """Periodically ping the HTTP endpoint; hosting may still suspend free instances."""
    await asyncio.sleep(10)
    port = os.getenv("PORT", "10000")
    render_url = os.getenv("RENDER_EXTERNAL_URL", f"http://127.0.0.1:{port}")
    
    logger.info(f"Self-pinger task started targeting: {render_url}")
    async with aiohttp.ClientSession() as session:
        while True:
            try:
                await asyncio.sleep(600)
                async with session.get(render_url) as resp:
                    logger.info(f"Self-ping status: {resp.status}")
            except Exception as e:
                logger.warning(f"Self-ping attempt failed: {e}")

async def start_web_server(app: web.Application) -> web.AppRunner:
    """Serve the health endpoint together with any routes already added to the app."""
    port = int(os.getenv("PORT", 10000))
    app.router.add_get("/", lambda req: web.Response(text="Bot is running!"))
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    logger.info(f"HTTP server listening on port {port}")
    return runner

async def wait_for_sigterm() -> None:
    """Keep the webhook process alive until the host stops it."""
    stop = asyncio.Event()
    with contextlib.suppress(NotImplementedError):  # Signal handlers are unavailable on Windows.
        asyncio.get_running_loop().add_signal_handler(signal.SIGTERM, stop.set)
    await stop.wait()
    logger.info("Received SIGTERM, shutting down.")

async def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is not set in the environment or .env file.")

    if not os.getenv("ALLOWED_USERS", "").strip():
        raise RuntimeError("ALLOWED_USERS is empty. Configure Telegram user IDs before starting the bot.")

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    
    # Include routers
    dp.include_router(commands.router)
    dp.include_router(downloader.router)

    # Render sets its public URL. A webhook lets an incoming message wake a stopped instance.
    public_url = os.getenv("RENDER_EXTERNAL_URL")
    # Derived from the token, so every instance registers the same secret.
    webhook_secret = hashlib.sha256(BOT_TOKEN.encode()).hexdigest()
    app = web.Application()
    if public_url:
        SimpleRequestHandler(dp, bot, secret_token=webhook_secret).register(app, path=WEBHOOK_PATH)

    if public_url or os.getenv("PORT"):
        runner = await start_web_server(app)
        asyncio.create_task(self_pinger_task())

    # Start background cleanup tasks
    asyncio.create_task(clean_temp_directories_task())
    
    # Set bot commands in Telegram menu
    await bot.set_my_commands([
        BotCommand(command="start", description="Start the bot"),
        BotCommand(command="help", description="Supported platforms"),
    ])

    if not public_url:
        logger.info("Bot is running in polling mode.")
        await dp.start_polling(bot)
        return

    await bot.set_webhook(
        public_url + WEBHOOK_PATH,
        secret_token=webhook_secret,
        allowed_updates=dp.resolve_used_update_types(),
    )
    logger.info("Bot is running in webhook mode.")
    # The webhook stays registered on shutdown: the next update must be able to wake the service.
    await wait_for_sigterm()
    await runner.cleanup()

if __name__ == "__main__":
    asyncio.run(main())
