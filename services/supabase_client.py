from __future__ import annotations

import logging
import os

import streamlit as st
from dotenv import load_dotenv

try:
    from supabase import Client, create_client
except Exception:  # pragma: no cover - optional dependency at runtime
    Client = object  # type: ignore[assignment]
    create_client = None


load_dotenv()
logger = logging.getLogger(__name__)


def is_supabase_enabled() -> bool:
    """USE_SUPABASE 환경변수가 truthy 값인지 확인한다."""
    return os.getenv("USE_SUPABASE", "false").lower() in {"1", "true", "yes"}


@st.cache_resource(show_spinner=False)
def get_supabase_client() -> Client | None:
    """Supabase 클라이언트를 생성해 캐시한다. 실패 시 None을 반환한다."""
    if not is_supabase_enabled() or create_client is None:
        return None
    url = os.getenv("SUPABASE_URL", "")
    key = os.getenv("SUPABASE_ANON_KEY", "")
    if not url or not key:
        return None
    try:
        return create_client(url, key)
    except Exception:
        logger.exception("Supabase 클라이언트 생성 실패")
        return None
