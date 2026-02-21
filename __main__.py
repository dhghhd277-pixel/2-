from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path


# Hosting fallback: if platform starts `python __main__.py` from repo root,
# force project root for runtime path resolution.
os.environ.setdefault("BOT_ROOT_DIR", os.path.abspath(os.path.dirname(__file__)))


def _discover_bot_main(start_dir: Path) -> Path | None:
    direct = start_dir / "bot" / "__main__.py"
    if direct.is_file():
        return direct

    for p in start_dir.rglob("__main__.py"):
        try:
            if p.parent.name == "bot":
                parts = {part.lower() for part in p.parts}
                if ".venv" in parts or "venv" in parts or "site-packages" in parts:
                    continue
                return p
        except Exception:
            continue
    return None


def _load_main() -> callable:
    try:
        from bot.__main__ import main as direct_main

        return direct_main
    except Exception:
        pass

    start_dir = Path(__file__).resolve().parent
    bot_main_path = _discover_bot_main(start_dir)
    if bot_main_path is None:
        entries = []
        try:
            entries = sorted([p.name for p in start_dir.iterdir()])
        except Exception:
            pass
        raise RuntimeError(
            "Cannot locate bot entrypoint. Expected 'bot/__main__.py'. "
            f"start_dir={start_dir} entries={entries}"
        )

    root_dir = str(bot_main_path.parent.parent.resolve())
    os.environ.setdefault("BOT_ROOT_DIR", root_dir)
    if root_dir not in sys.path:
        sys.path.insert(0, root_dir)

    spec = importlib.util.spec_from_file_location("bot_runtime_main", str(bot_main_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot create import spec for {bot_main_path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    main_fn = getattr(module, "main", None)
    if not callable(main_fn):
        raise RuntimeError(f"Entrypoint has no callable main(): {bot_main_path}")
    return main_fn


main = _load_main()


if __name__ == "__main__":
    main()
