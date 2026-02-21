from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


def _project_root() -> str:
    forced = os.getenv("BOT_ROOT_DIR", "").strip()
    if forced:
        if os.path.isabs(forced):
            return os.path.abspath(forced)
        return os.path.abspath(os.path.join(os.getcwd(), forced))

    try:
        here = os.path.abspath(os.path.dirname(__file__))
        if os.path.basename(here).lower() == "bot":
            return os.path.abspath(os.path.join(here, ".."))
        return here
    except Exception:
        return os.getcwd()


def _resolve_env_path() -> str:
    forced = os.getenv("BOT_ENV_FILE", "").strip()
    if forced:
        if os.path.isabs(forced):
            return forced
        return os.path.abspath(os.path.join(_project_root(), forced))
    return os.path.join(_project_root(), ".env")


def _resolve_db_path(raw: str) -> str:
    value = (raw or "").strip() or "bot.db"
    if os.path.isabs(value):
        return value
    return os.path.abspath(os.path.join(_project_root(), value))


@dataclass(frozen=True)
class Settings:
    bot_token: str
    admin_id: int
    admin_ids: frozenset[int]
    database_path: str
    bot_username: str | None = None
    channel_chat_id: int | None = None
    channel_url: str | None = None
    channel_display: str | None = None

    @staticmethod
    def from_env() -> "Settings":
        # Always load .env from project root (or BOT_ENV_FILE),
        # not from the process working directory.
        load_dotenv(dotenv_path=_resolve_env_path(), override=False)
        token = os.getenv("BOT_TOKEN", "").strip()
        if not token:
            raise RuntimeError("BOT_TOKEN is not set. Create .env from .env.example")

        admin_id_raw = os.getenv("ADMIN_ID", "").strip()
        if not admin_id_raw:
            raise RuntimeError("ADMIN_ID is not set")

        admin_ids_raw = os.getenv("ADMIN_IDS", "").strip()
        admin_ids: set[int] = set()
        try:
            admin_ids.add(int(admin_id_raw))
        except Exception:
            pass
        if admin_ids_raw:
            for part in admin_ids_raw.replace(";", ",").replace(" ", ",").split(","):
                part = part.strip()
                if not part:
                    continue
                if part.lstrip("-").isdigit():
                    try:
                        admin_ids.add(int(part))
                    except Exception:
                        pass

        db_path = _resolve_db_path(os.getenv("DATABASE_PATH", "bot.db"))
        bot_username = os.getenv("BOT_USERNAME", "").strip() or None

        channel_chat_id_raw = os.getenv("CHANNEL_CHAT_ID", "").strip()
        if channel_chat_id_raw:
            channel_chat_id = int(channel_chat_id_raw)
        else:
            # Default channel (can be overridden via .env)
            channel_chat_id = -1003594652918

        channel_url = os.getenv("CHANNEL_URL", "").strip() or "https://t.me/+3JyJWd_DKI5jNTEy"
        channel_display = os.getenv("CHANNEL_DISPLAY", "").strip() or "канал"

        return Settings(
            bot_token=token,
            admin_id=int(admin_id_raw),
            admin_ids=frozenset(admin_ids or {int(admin_id_raw)}),
            database_path=db_path,
            bot_username=bot_username,
            channel_chat_id=channel_chat_id,
            channel_url=channel_url,
            channel_display=channel_display,
        )
