import asyncio
import hashlib
import hmac
import json
import unittest
from urllib.parse import urlencode

from tgkit.auth import verify_webapp_init_data
from tgkit.queue import AsyncWorkerPool
from tgkit.ratelimit import SlidingWindowLimiter


def _build_signed_init_data(bot_token: str, auth_date: int) -> str:
    params = {
        "auth_date": str(auth_date),
        "query_id": "AAHdF6IQAAAAAN0XohDhrOrc",
        "user": json.dumps({"id": 7622257002, "first_name": "Alex"}, separators=(",", ":")),
    }
    check = "\n".join(f"{k}={params[k]}" for k in sorted(params))
    secret = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    params["hash"] = hmac.new(secret, check.encode("utf-8"), hashlib.sha256).hexdigest()
    return urlencode(params)


class TgKitTests(unittest.TestCase):
    def test_init_data_verification(self) -> None:
        token = "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11"
        raw = _build_signed_init_data(token, auth_date=1_700_000_000)
        parsed = verify_webapp_init_data(raw, token, max_age_sec=600, now=1_700_000_100)
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed["user"]["id"], 7622257002)
        self.assertIsNone(verify_webapp_init_data(raw, token, max_age_sec=60, now=1_700_000_500))
        self.assertIsNone(verify_webapp_init_data(raw + "&tamper=1", token, now=1_700_000_100))

    def test_rate_limiter_and_queue(self) -> None:
        lim = SlidingWindowLimiter(max_requests=2, window_sec=10.0)
        self.assertTrue(lim.allow("u1", now=1.0))
        self.assertTrue(lim.allow("u1", now=2.0))
        self.assertFalse(lim.allow("u1", now=3.0))
        self.assertTrue(lim.allow("u1", now=12.0))

        async def _run() -> list[int]:
            seen: list[int] = []
            pool = AsyncWorkerPool(concurrency=2)
            await pool.start()
            async def _job(x: int) -> None:
                seen.append(x)
            for i in (1, 2, 3):
                await pool.enqueue(_job, i)
            await pool._queue.join()
            await pool.stop()
            return sorted(seen)

        self.assertEqual(asyncio.run(_run()), [1, 2, 3])


if __name__ == "__main__":
    unittest.main()
