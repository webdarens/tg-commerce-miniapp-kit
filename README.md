# tg-commerce-miniapp-kit

Reusable primitives for Telegram Bots and Mini Apps:

- `auth.py` — strict Telegram WebApp `initData` HMAC-SHA256 verification and `auth_date` replay guard.
- `ratelimit.py` — sliding-window per-user rate limiter.
- `queue.py` — bounded asyncio worker pool for webhook/payment background tasks.

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```
