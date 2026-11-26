from __future__ import annotations

import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl


def verify_webapp_init_data(
    init_data: str,
    bot_token: str,
    max_age_sec: int = 86400,
    now: int | None = None,
) -> dict[str, object] | None:
    """Verify Telegram WebApp initData per official HMAC-SHA256 specification."""
    if not init_data or not bot_token:
        return None
    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = pairs.pop("hash", "")
    if not received_hash:
        return None

    try:
        auth_date = int(pairs.get("auth_date", "0"))
    except ValueError:
        return None
    cur = int(time.time()) if now is None else now
    if auth_date <= 0 or (cur - auth_date) > max_age_sec:
        return None

    data_check = "\n".join(f"{k}={pairs[k]}" for k in sorted(pairs))
    secret_key = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    calc_hash = hmac.new(secret_key, data_check.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(calc_hash, received_hash.lower()):
        return None

    result: dict[str, object] = dict(pairs)
    if "user" in pairs:
        try:
            result["user"] = json.loads(pairs["user"])
        except json.JSONDecodeError:
            pass
    return result
