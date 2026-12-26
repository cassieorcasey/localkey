import json
import math

import pytest

from localkey import ClassLimit, RandomRequest, generate, generators, plan
from localkey.browser import dispatch
from localkey.cli import main
from localkey.constraints import Counter, NormalizedPolicy
from localkey.errors import (
    BelowMinimumEntropy,
    GenerationExhausted,
    InvalidPolicy,
    ResourceError,
    UnsatisfiablePolicy,
)


@pytest.mark.parametrize(
    "limits",
    [
        (ClassLimit("digits", 4, 2),),
        (ClassLimit("digits", True),),
        (ClassLimit("digits", 0, True),),
        (ClassLimit("unknown"),),
        (ClassLimit("lowercase", -1),),
        (ClassLimit("lowercase", 0, 257),),
        (ClassLimit("digits"), ClassLimit("digits")),
    ],
)
def test_invalid_quota(limits: tuple[ClassLimit, ...]) -> None:
    with pytest.raises(InvalidPolicy) as exc:
        plan(RandomRequest(class_limits=limits))
    assert exc.value.reason_code == "invalid_quota"


@pytest.mark.parametrize(
    "policy_request",
    [
        RandomRequest(class_limits=(ClassLimit("digits", 0, 0),)),
        RandomRequest(alphabet="aB", class_limits=(ClassLimit("digits", 1),)),
        RandomRequest(
            alphabet="a1",
            forbidden_characters="1",
            class_limits=(ClassLimit("digits", 1),),
        ),
        RandomRequest(
            alphabet="aB",
            length=3,
            class_limits=(ClassLimit("lowercase", 0, 1), ClassLimit("uppercase", 0, 1)),
        ),
    ],
)
def test_infeasible(policy_request: RandomRequest) -> None:
    with pytest.raises(UnsatisfiablePolicy):
        plan(policy_request)


def fail_rank(total: int) -> int:
    raise RuntimeError("PRIVATE")


def test_preview_adaptive_and_fail_closed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(generators, "draw_rank", fail_rank)
    p = plan(
        RandomRequest(
            alphabet="a1", length=3, class_limits=(ClassLimit("digits", 0, 0),)
        )
    )
    assert p.entropy.possibilities == 1 and not p.accepted
    with pytest.raises(BelowMinimumEntropy):
        generate(
            RandomRequest(
                alphabet="a1", length=3, class_limits=(ClassLimit("digits", 0, 0),)
            )
        )
    with pytest.raises(BelowMinimumEntropy):
        generate(RandomRequest(length=8))
    with pytest.raises(InvalidPolicy):
        generate(RandomRequest(class_limits=(ClassLimit("digits", -1),)))
    with pytest.raises(UnsatisfiablePolicy) as exc:
        generate(
            RandomRequest(
                alphabet="ab",
                min_length=1,
                max_length=4,
                minimum_bits=1,
                target_bits=3,
                class_limits=(ClassLimit("lowercase", 0, 2),),
            )
        )
    assert exc.value.maximum_bits == 2
    with pytest.raises(GenerationExhausted) as failure:
        generate(RandomRequest())
    assert "PRIVATE" not in str(failure.value)


def test_budget_before_rng(monkeypatch: pytest.MonkeyPatch) -> None:
    def limited(policy: NormalizedPolicy) -> Counter:
        return Counter(policy, state_cap=1)

    monkeypatch.setattr("localkey.planner.Counter", limited)
    monkeypatch.setattr(generators, "draw_rank", fail_rank)
    for operation in (plan, generate):
        for request in (RandomRequest(), RandomRequest(target_bits=128)):
            with pytest.raises(ResourceError) as exc:
                operation(request)
            assert exc.value.reason_code == "constraint_budget_exceeded"
            assert not hasattr(exc.value, "maximum_bits")


@pytest.mark.parametrize("last", [False, True])
def test_rank_endpoint(last: bool, monkeypatch: pytest.MonkeyPatch) -> None:
    request = RandomRequest(
        length=24,
        class_limits=(ClassLimit("digits", 4, 4), ClassLimit("symbols", 0, 3)),
    )
    p = plan(request)
    calls: list[int] = []

    def draw(total: int) -> int:
        calls.append(total)
        return total - 1 if last else 0

    monkeypatch.setattr(generators, "draw_rank", draw)
    result = generate(request)
    assert calls == [p.entropy.possibilities]
    assert sum(c.isdigit() for c in result.value) == 4
    assert sum(c in generators.SYMBOLS for c in result.value) <= 3
    assert result.plan == p and result.value not in repr(result)
    assert p.sampling_strategy == "exact-unrank"
    assert p.minimum_margin_bits == p.entropy.final_bits - 60


def test_capacity_limited_target() -> None:
    # Only one lowercase character may occur, and exactly three uppercase.
    # The maximum occurs at length four (four permutations).
    r = RandomRequest(
        alphabet="aB",
        minimum_bits=0.1,
        target_bits=2.1,
        class_limits=(ClassLimit("lowercase", 0, 1), ClassLimit("uppercase", 3, 3)),
    )
    with pytest.raises(UnsatisfiablePolicy) as exc:
        plan(r)
    assert exc.value.maximum_bits == math.log2(4)


def test_cli_quota(capsys: pytest.CaptureFixture[str]) -> None:
    assert (
        main(
            [
                "--explain-only",
                "random",
                "--min-class",
                "digits=4",
                "--max-class",
                "digits=4",
            ]
        )
        == 0
    )
    out, err = capsys.readouterr()
    assert not out and "exact-unrank" in err and "margin" in err
    for args in [
        ["--min-class", "digits=1", "--min-class", "digits=2"],
        ["--exact-class", "digits=1", "--max-class", "digits=2"],
        ["--min-class", "digits=\uff11"],
        ["--max-class", "digits=257"],
    ]:
        assert main(["random", *args]) == 2
        assert not capsys.readouterr().out


def test_cli_zero_quota(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--explain-only", "random", "--exact-class", "digits=0"]) == 1
    assert not capsys.readouterr().out
    assert (
        main(["--explain-only", "random", "--no-require", "--exact-class", "digits=0"])
        == 0
    )
    assert not capsys.readouterr().out


def test_browser_limits() -> None:
    options = dict(
        mode="random",
        length=24,
        class_limits=[dict(name="digits", min_count=4, max_count=4)],
    )
    preview = dispatch(json.dumps(options), False)
    assert preview["ok"] and preview["strategy"] == "exact-unrank"
    assert isinstance(preview["possibilities"], str) and "value" not in preview
    result = dispatch(json.dumps(options), True)
    value = result["value"]
    assert isinstance(value, str)
    assert sum(c.isdigit() for c in value) == 4
    malformed_payloads: list[object] = [
        None,
        {},
        [dict(name="digits", min_count=True)],
        [dict(name="digits", extra=1)],
        [dict(min_count=1)],
    ]
    for malformed in malformed_payloads:
        response = dispatch(
            json.dumps(dict(mode="random", class_limits=malformed)), True
        )
        assert response["kind"] == "InvalidPolicy" and "value" not in response
    unbounded = dispatch(
        '{"mode":"random","class_limits":[{"name":"digits","max_count":null}]}',
        False,
    )
    assert unbounded["ok"]
    response = dispatch('{"mode":"phrase","class_limits":[]}', False)
    assert response["kind"] == "InvalidPolicy"
