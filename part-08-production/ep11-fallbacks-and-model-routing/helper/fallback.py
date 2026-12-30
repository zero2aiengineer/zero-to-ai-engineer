"""Timeouts, retries, fallbacks, a circuit breaker and a router (Production #11)."""
import os, time, random
import anthropic

PRIMARY = os.environ["PRIMARY_MODEL"]   # pick current model IDs from the
BACKUP = os.environ["BACKUP_MODEL"]     # provider's models page
SMALL = os.environ["SMALL_MODEL"]
primary = anthropic.Anthropic(base_url=os.environ["PRIMARY_URL"],
                              timeout=2.0, max_retries=0)
backup = anthropic.Anthropic(base_url=os.environ["BACKUP_URL"],
                             timeout=2.0, max_retries=0)

# --- retry: only errors that may pass on their own ---
RETRY = {408, 409, 429}


def retryable(e):
    if isinstance(e, anthropic.APIConnectionError):
        return True          # includes APITimeoutError
    if isinstance(e, anthropic.APIStatusError):
        if e.response.headers.get("x-should-retry") == "false":
            return False
        return e.status_code in RETRY or e.status_code >= 500
    return False


rng = random.Random(11)


def backoff(n, retry_after=None):
    if retry_after:
        return float(retry_after)
    cap = min(8.0, 0.5 * 2 ** n)
    return cap * rng.uniform(0.5, 1)


def label(e):
    return str(getattr(e, "status_code", type(e).__name__))


def once(client, model, q):
    r = client.messages.create(model=model, max_tokens=300,
                               messages=[{"role": "user", "content": q}])
    return r.content[0].text


def call_with_retry(client, model, q, tries=3, trail=None):
    trail = [] if trail is None else trail
    for n in range(tries):
        try:
            text = once(client, model, q)
            trail.append("ok")
            return text
        except anthropic.APIError as e:
            if not retryable(e):
                trail.append(label(e) + " no retry")
                raise
            if n == tries - 1:
                trail.append(label(e) + " give up")
                raise
            ra = None
            if isinstance(e, anthropic.APIStatusError):
                ra = e.response.headers.get("retry-after")
            wait = backoff(n, ra)
            trail.append(f"{label(e)} wait {wait:.2f}")
            time.sleep(wait)


# --- circuit breaker: stop calling a primary that keeps failing ---
class Breaker:
    def __init__(self, fails=3, cool=5.0):
        self.fails, self.cool = fails, cool
        self.count, self.opened = 0, None

    def state(self):
        if self.opened is None:
            return "closed"
        if time.monotonic() - self.opened < self.cool:
            return "open"
        return "half-open"

    def allow(self):
        s = self.state()
        if s == "half-open":
            self.opened = time.monotonic()  # one test call at a time
        return s != "open"

    def success(self):
        self.count, self.opened = 0, None

    def failure(self):
        self.count += 1
        if self.opened is not None or self.count >= self.fails:
            self.opened = time.monotonic()


# --- route by difficulty ---
HARD = {"why", "compare", "both", "but", "instead",
        "wrong", "twice", "complaint", "exception"}


DROP = str.maketrans("?,.!", "    ")


def difficulty(q):
    words = q.lower().translate(DROP).split()
    orders = sum(w.startswith("bk-") for w in words)
    score = ((len(words) > 20) + (orders >= 2)
             + bool(HARD & set(words)))
    return "hard" if score else "easy"


def pick_model(q):
    return SMALL if difficulty(q) == "easy" else PRIMARY


# --- the whole ladder ---
CANNED = ("Sorry, the helper can't answer right now. Our support team "
          "answers chat 8 am to 8 pm, Mon to Sat (UK time).")
CACHE = {}
CONFIG = {"route": False, "breaker": True}
breaker = Breaker()


def key(q):
    return " ".join(q.lower().split())


def answer(q):
    t0 = time.perf_counter()
    model = pick_model(q) if CONFIG["route"] else PRIMARY
    route = difficulty(q) if CONFIG["route"] else None
    trail, text, source, used = [], None, None, None
    use_breaker = CONFIG["breaker"]
    if not use_breaker or breaker.allow():
        try:
            text = call_with_retry(primary, model, q, trail=trail)
            source, used = "primary", model
            breaker.success()
        except anthropic.APIError as e:
            if retryable(e):
                breaker.failure()
            else:  # 400: our request is wrong; another model won't fix it
                return done(q, t0, "canned", None, trail, route, CANNED)
    else:
        trail.append("breaker open")
    if text is None:
        try:
            text = call_with_retry(backup, BACKUP, q, tries=2, trail=trail)
            source, used = "backup", BACKUP
        except anthropic.APIError:
            pass
    if text is not None:
        CACHE[key(q)] = text
    elif key(q) in CACHE:
        text, source = CACHE[key(q)], "cache"
    else:
        text, source = CANNED, "canned"
    return done(q, t0, source, used, trail, route, text)


def done(q, t0, source, model, trail, route, text):
    return {"reply": text, "source": source, "model": model,
            "trail": trail, "route": route,
            "ms": round((time.perf_counter() - t0) * 1000)}
