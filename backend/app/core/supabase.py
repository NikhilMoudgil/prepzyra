from __future__ import annotations

import requests

from app.core.config import (
    SUPABASE_ANON_KEY,
    SUPABASE_SERVICE_ROLE_KEY,
    SUPABASE_STORAGE_BUCKET,
    SUPABASE_URL,
)


def is_supabase_configured() -> bool:
    return bool(SUPABASE_URL and (SUPABASE_ANON_KEY or SUPABASE_SERVICE_ROLE_KEY))


def verify_supabase_token(access_token: str) -> dict | None:
    """Verify a Supabase Auth access token and return user info if valid."""
    api_key = SUPABASE_ANON_KEY or SUPABASE_SERVICE_ROLE_KEY
    if not SUPABASE_URL or not api_key:
        return None

    try:
        resp = requests.get(
            f"{SUPABASE_URL}/auth/v1/user",
            headers={
                "apikey": api_key,
                "Authorization": f"Bearer {access_token}",
            },
            timeout=10,
        )
        if resp.status_code != 200:
            return None
        data = resp.json()
        email = (data.get("email") or "").strip().lower()
        if not email:
            return None
        meta = data.get("user_metadata") or {}
        name = meta.get("full_name") or meta.get("name") or email.split("@")[0]
        return {"email": email, "name": name}
    except requests.RequestException:
        return None


def upload_to_supabase_storage(
    storage_key: str,
    content: bytes,
    content_type: str = "application/octet-stream",
) -> str | None:
    """Upload a file to Supabase Storage when SUPABASE_SERVICE_ROLE_KEY is configured."""
    if not SUPABASE_URL or not SUPABASE_SERVICE_ROLE_KEY:
        return None

    url = f"{SUPABASE_URL}/storage/v1/object/{SUPABASE_STORAGE_BUCKET}/{storage_key}"
    resp = requests.post(
        url,
        headers={
            "apikey": SUPABASE_SERVICE_ROLE_KEY,
            "Authorization": f"Bearer {SUPABASE_SERVICE_ROLE_KEY}",
            "Content-Type": content_type,
            "x-upsert": "true",
        },
        data=content,
        timeout=30,
    )
    resp.raise_for_status()
    return f"{SUPABASE_URL}/storage/v1/object/public/{SUPABASE_STORAGE_BUCKET}/{storage_key}"
