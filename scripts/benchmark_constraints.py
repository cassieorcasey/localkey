"""Measure planning/generation without displaying secrets or ranks."""

import argparse
import json
import platform
import statistics
import time
import tracemalloc
from collections.abc import Callable
from contextlib import suppress
from functools import partial

from localkey import (
    ClassLimit,
    PhraseRequest,
    RandomRequest,
    generate,
    plan,
    random_password,
)
from localkey.errors import PolicyError, ResourceError
from localkey.planner import prepare


def measure(operation: Callable[[], object], repeats: int) -> dict[str, object]:
    timings: list[float] = []
    status = "ok"
    with suppress(PolicyError, ResourceError):
        operation()
    for _ in range(repeats):
        start = time.perf_counter()
        try:
            operation()
        except (PolicyError, ResourceError) as exc:
            status = type(exc).__name__
        timings.append((time.perf_counter() - start) * 1000)
    tracemalloc.start()
    with suppress(PolicyError, ResourceError):
        operation()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {
        "status": status,
        "median_ms": round(statistics.median(timings), 3),
        "p95_ms": round(sorted(timings)[(95 * repeats + 99) // 100 - 1], 3),
        "peak_bytes": peak,
    }


def round_trip(request: RandomRequest | PhraseRequest) -> None:
    plan(request)
    generate(request)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeats", type=int, default=30)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("repeats must be positive")
    scenarios: dict[str, RandomRequest | PhraseRequest] = {
        "default": RandomRequest(),
        "max_length": RandomRequest(length=256),
        "target128": RandomRequest(target_bits=128),
        "quota": RandomRequest(
            length=24,
            class_limits=(ClassLimit("digits", 4, 4), ClassLimit("symbols", 0, 3)),
        ),
        "adaptive_quota": RandomRequest(
            target_bits=128,
            class_limits=(ClassLimit("digits", 4, 4), ClassLimit("symbols", 0, 3)),
        ),
        "impossible": RandomRequest(target_bits=128, max_length=8),
        "stress": RandomRequest(
            length=256,
            class_limits=(
                ClassLimit("digits", 128, 128),
                ClassLimit("uppercase", 64, 64),
            ),
        ),
        "phrase": PhraseRequest(),
    }
    print(
        json.dumps(
            {
                "platform": platform.platform(),
                "cpu": platform.processor(),
                "python": platform.python_version(),
                "repeats": args.repeats,
            }
        ),
        flush=True,
    )
    for name, request in scenarios.items():
        result: dict[str, object] = {
            "plan": measure(partial(plan, request), args.repeats),
            "generate": measure(partial(generate, request), args.repeats),
        }
        try:
            prepared = prepare(request)
            if prepared.plan.accepted:
                result["round_trip"] = measure(
                    partial(round_trip, request), args.repeats
                )
            if prepared.counter:
                result["states"] = len(prepared.counter.memo)
                result["transitions"] = prepared.counter.transitions
        except (PolicyError, ResourceError):
            pass
        print(json.dumps({"scenario": name, **result}), flush=True)
    print(
        json.dumps(
            {"scenario": "legacy", "generate": measure(random_password, args.repeats)}
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
