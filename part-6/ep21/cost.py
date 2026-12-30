"""Money and time for the answer step. MADE-UP numbers, for the maths
only: check the provider's pricing page and measure your own latency."""
ANSWER_MS = 1500  # made-up: time for the model to write a reply


def per_question(t_in, t_out=60, usd=(1.80, 9.00)):
    usd_in, usd_out = usd  # made-up prices
    return (t_in*usd_in + t_out*usd_out) / 1e6


def per_day(t_in, n=10_000, usd=(1.80, 9.00)):
    """USD a day for n questions (t_out: 60 example tokens)."""
    return round(per_question(t_in, usd=usd) * n, 2)


def vector_bytes(n, dims=384):
    return n * dims * 4  # 4 bytes a number
