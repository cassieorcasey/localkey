import itertools
import json
import math
import random
from collections.abc import Sequence
from pathlib import Path

import pytest

from localkey import PhraseRequest as P
from localkey import RandomRequest as R
from localkey import (
    generate,
    generators,
    plan,
    wordlists,
)
from localkey.browser import dispatch
from localkey.cli import main
from localkey.entropy import valid_count
from localkey.errors import (
    BelowMinimumEntropy,
    GenerationExhausted,
    InvalidPolicy,
    ResourceError,
    UnsatisfiablePolicy,
)


def test_optional_oracle() -> None:
    classes = ["ab", "C", "1", "?"]
    for n in range(5):
        for required in itertools.combinations(classes, n):
            expected = sum(
                all(set(word).intersection(c) for c in required)
                for word in itertools.product("abC1?", repeat=4)
            )
            assert valid_count(list(map(len, required)), 4, alphabet_size=5) == expected
    with pytest.raises(ValueError):
        valid_count([1] * 5, 4)


@pytest.mark.parametrize("v", [math.nan, math.inf, -math.inf, 0, -1, True])
def test_thresholds(v: float) -> None:
    for request in (R(minimum_bits=v, strict=True), P(target_bits=v)):
        with pytest.raises(InvalidPolicy):
            plan(request)


@pytest.mark.parametrize(
    "r",
    [
        R(length=True),
        R(length=257),
        R(min_length=22, max_length=21),
        R(enabled_classes=()),
        R(alphabet="aa"),
        R(alphabet="a "),
        R(alphabet="ab", enabled_classes=("digits",)),
        R(target_bits=59),
        R(length=20, target_bits=80),
        P(words=33),
        P(separator="a"),
        P(separator=""),
        P(words=2, target_bits=80),
        P(capitalization="all"),
        P(output_max_chars=0),
    ],
)
def test_invalid(r: R | P) -> None:
    with pytest.raises(InvalidPolicy):
        generate(r)


class Trap:
    def choice(self, seq: Sequence[str]) -> str:
        raise RuntimeError("PRIVATE")


def test_no_rng(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(generators, "_DEFAULT_RNG", Trap())
    assert plan(R(target_bits=128)).effective_length == 20
    assert plan(R(length=19)).entropy.final_bits < 128
    assert plan(P(target_bits=100)).effective_length == 8
    assert plan(P(words=7)).entropy.final_bits < 100
    assert plan(P()).effective_length == 7
    assert plan(P(minimum_bits=100, strict=True)).effective_length == 8
    with pytest.raises(BelowMinimumEntropy):
        generate(R(length=8))
    with pytest.raises(UnsatisfiablePolicy) as err:
        generate(R(max_length=8, target_bits=128))
    assert err.value.maximum_bits == plan(R(length=8)).entropy.final_bits
    with pytest.raises(UnsatisfiablePolicy):
        generate(
            R(alphabet="ab1", forbidden_characters="1", required_classes=("digits",))
        )
    with pytest.raises(GenerationExhausted) as failure:
        generate(P())
    assert "PRIVATE" not in str(failure.value)


def test_boundary() -> None:
    h = plan(R(length=20)).entropy
    assert h.baseline_bits - h.constraint_penalty_bits == pytest.approx(h.final_bits)
    assert plan(R(target_bits=h.final_bits)).effective_length == 20
    assert (
        plan(R(target_bits=math.nextafter(h.final_bits, math.inf))).effective_length
        == 21
    )
    assert plan(R(length=256)).entropy.possibilities.bit_length() > 1024


def fail_rank(total: int) -> int:
    raise RuntimeError("PRIVATE")


class First:
    def choice(self, seq: Sequence[str]) -> str:
        return seq[0]


def test_phrase(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(generators, "_DEFAULT_RNG", First())
    r = generate(
        P(words=7, capitalization="random-initial", separator=".", output_max_chars=69)
    )
    assert r.value.split(".") == [wordlists.load_words()[0]] * 7
    assert r.plan.entropy.possibilities == (7776 * 2) ** 7
    assert r.plan.entropy.randomization_bits == 7
    assert r.value not in repr(r)
    with pytest.raises(UnsatisfiablePolicy):
        generate(P(output_max_chars=68))
    monkeypatch.setattr(generators, "draw_rank", fail_rank)
    with pytest.raises(GenerationExhausted):
        generate(R())


def test_custom(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(generators, "draw_rank", random.Random(42).randrange)
    r = generate(
        R(
            alphabet="abZ2?0",
            required_classes=("digits",),
            exclude_ambiguous=True,
            forbidden_characters="?",
            length=32,
        )
    )
    assert set(r.value) <= set("abZ2") and "2" in r.value
    assert r.plan.entropy.possibilities == 4**32 - 3**32


def test_data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    words = wordlists.load_words()
    assert len(set(words) | {w.capitalize() for w in words}) == 15552
    root = tmp_path / "data/wordlists"
    root.mkdir(parents=True)
    monkeypatch.setattr(wordlists, "files", lambda _: tmp_path)
    with pytest.raises(ResourceError):
        plan(P())
    (root / "metadata.json").write_text("{}")
    (root / "eff.txt").write_text("test")
    with pytest.raises(ResourceError):
        generate(P())


@pytest.mark.parametrize(
    ("args", "code"),
    [
        ("--strict --min-bits 150 random", 1),
        ("--min-bits nan random", 2),
        ("--explain-only phrase --target-bits 100", 0),
        ("--explain-only random -l 8", 1),
        ("random --target-bits 128 --max-length 8", 1),
        ("random --alphabet abc --no-upper", 2),
    ],
)
def test_no_stdout(args: str, code: int, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(args.split()) == code
    out, err = capsys.readouterr()
    assert not out and err


def test_cli_failure(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(generators, "draw_rank", fail_rank)
    assert main(["random"]) == 3
    out, err = capsys.readouterr()
    assert not out and "PRIVATE" not in err
    for args in (
        ["random", "--no-require", "--require-class", "digits"],
        ["phrase", "--length", "1"],
        ["random", "--length", "20", "--target-bits", "128"],
    ):
        with pytest.raises(SystemExit) as exc:
            main(args)
        assert exc.value.code == 2


def test_bridge() -> None:
    for bad in [
        dict(mode="random", length=8),
        dict(mode="phrase", words=None),
        dict(mode="random", words=3),
        dict(mode="random", minimum_bits=1),
        dict(mode="phrase", words=1.2),
    ]:
        for issue in [True, False]:
            r = dispatch(json.dumps(bad), issue)
            assert not r["ok"] and "value" not in r
    preview = dispatch('{"mode":"phrase"}', False)
    assert preview["ok"] and "value" not in preview
    assert dispatch('{"mode":"phrase"}', True)["value"]
