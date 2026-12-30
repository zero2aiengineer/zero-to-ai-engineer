"""A client-side token bucket: take() waits until a request is allowed."""
import asyncio, time


class Bucket:
    def __init__(self, rate, size):
        self.rate, self.size = rate, size
        self.tokens, self.t = size, time.monotonic()

    def wait_time(self):
        now = time.monotonic()
        gained = (now - self.t) * self.rate
        self.tokens = min(self.size,
                          self.tokens + gained)
        self.t = now
        return max(0, (1 - self.tokens) / self.rate)

    def take(self):
        while (w := self.wait_time()) > 0:
            time.sleep(w)
        self.tokens -= 1

    async def atake(self):
        while (w := self.wait_time()) > 0:
            await asyncio.sleep(w)
        self.tokens -= 1
