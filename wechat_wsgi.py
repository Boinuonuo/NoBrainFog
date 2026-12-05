"""Gunicorn entrypoint for the WeCom adapter."""

import os
from pathlib import Path

from dotenv import load_dotenv

from adapters import create_adapter
from main import build_config, check_env


def create_app():
    env_path = Path(os.environ["NBF_ENV_FILE"]).expanduser().resolve()
    load_dotenv(env_path, override=True)
    if os.getenv("ADAPTER_TYPE", "").strip().lower() != "wechat_work":
        raise RuntimeError("NBF_ENV_FILE must configure ADAPTER_TYPE=wechat_work")
    if not check_env():
        raise RuntimeError("NoBrainFog WeCom configuration is incomplete")
    return create_adapter("wechat_work", build_config()).app


app = create_app()
