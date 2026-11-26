from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import Any


class AsyncWorkerPool:
    """Bounded asyncio job queue with fixed worker count."""

    def __init__(self, concurrency: int = 4, maxsize: int = 200) -> None:
        self.concurrency = max(1, concurrency)
        self._queue: asyncio.Queue[tuple[Callable[[Any], Awaitable[None]], Any]] = asyncio.Queue(maxsize=maxsize)
        self._workers: list[asyncio.Task[None]] = []
        self._running = False

    async def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._workers = [asyncio.create_task(self._worker()) for _ in range(self.concurrency)]

    async def _worker(self) -> None:
        while self._running:
            try:
                fn, item = await self._queue.get()
            except asyncio.CancelledError:
                break
            try:
                await fn(item)
            finally:
                self._queue.task_done()

    async def enqueue(self, fn: Callable[[Any], Awaitable[None]], payload: Any) -> None:
        await self._queue.put((fn, payload))

    async def stop(self) -> None:
        self._running = False
        for w in self._workers:
            w.cancel()
        if self._workers:
            await asyncio.gather(*self._workers, return_exceptions=True)
        self._workers.clear()
