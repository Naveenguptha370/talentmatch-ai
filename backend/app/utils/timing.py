"""Elapsed duration formatting helper for API latency headers."""
import time


def elapsed_ms(start_perf: float) -> str:
    return f"{(time.perf_counter() - start_perf) * 1000:.2f}ms"
