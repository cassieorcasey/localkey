"""CLI Chipper. Diagnostik selalu ke stderr."""

import argparse
import sys
from collections.abc import Sequence
from typing import NoReturn

from . import (
    ClassLimit,
    GenerationPlan,
    PhraseRequest,
    RandomRequest,
    __version__,
    generate,
    plan,
)
from .errors import InvalidPolicy, PolicyError, ResourceError
from .policy import CLASSES


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        self.exit(2, "Argumen tidak valid. Gunakan --help untuk melihat opsi.\n")


FLAGS = {
    "lower": "lowercase",
    "upper": "uppercase",
    "digits": "digits",
    "symbols": "symbols",
}


def build_parser() -> argparse.ArgumentParser:
    parser = Parser(
        prog="localkey",
        description="Buat password atau frasa secara lokal.",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--version", action="version", version=f"LocalKey {__version__} (Chipper 1.1)"
    )
    parser.add_argument(
        "--min-bits", type=float, default=60, help="ambang minimum (default 60)"
    )
    parser.add_argument("--strict", action="store_true", help="minimal 80 bit")
    parser.add_argument(
        "--show-entropy", action="store_true", help="tampilkan rincian entropi"
    )
    parser.add_argument(
        "--explain-only", action="store_true", help="pratinjau tanpa password"
    )
    sub = parser.add_subparsers(dest="mode", required=True)
    rand = sub.add_parser("random", help="karakter acak", allow_abbrev=False)
    phrase = sub.add_parser("phrase", help="frasa dari daftar EFF", allow_abbrev=False)
    for command, key, limit in [(rand, "length", 256), (phrase, "words", 32)]:
        group = command.add_mutually_exclusive_group()
        group.add_argument(
            "--target-bits", type=float, help="cari panjang terkecil untuk target"
        )
        group.add_argument(
            *(["-l", "--length"] if key == "length" else ["--words"]), type=int
        )
        command.add_argument("--min-" + key, type=int, default=1)
        command.add_argument("--max-" + key, type=int, default=limit)
    for key in FLAGS:
        rand.add_argument("--no-" + key, action="store_true")
    rand.add_argument("--exclude-ambiguous", action="store_true")
    group = rand.add_mutually_exclusive_group()
    group.add_argument("--no-require", action="store_true")
    group.add_argument("--require-class", action="append", choices=tuple(CLASSES))
    for kind in ("min", "max", "exact"):
        rand.add_argument(
            f"--{kind}-class", action="append", default=[], metavar="NAME=N"
        )
    rand.add_argument("--alphabet")
    rand.add_argument("--forbid", default="")
    phrase.add_argument("--wordlist", default="eff")
    phrase.add_argument("--separator", default="-")
    phrase.add_argument(
        "--capitalization", default="none", choices=("none", "random-initial")
    )
    phrase.add_argument("--max-output-length", type=int)
    return parser


def class_limits(a: argparse.Namespace) -> tuple[ClassLimit, ...]:
    values: dict[str, dict[str, int]] = {}
    for kind in ("min", "max", "exact"):
        for raw in getattr(a, kind + "_class"):
            name, sep, number = raw.partition("=")
            if (
                not sep
                or name not in CLASSES
                or not number.isascii()
                or not number.isdecimal()
                or len(number.lstrip("0")) > 3
            ):
                raise InvalidPolicy(
                    "Kuota kelas tidak valid.", reason_code="invalid_quota"
                )
            n = int(number.lstrip("0") or "0")
            existing = values.setdefault(name, {})
            if (
                n > 256
                or kind in existing
                or "exact" in existing
                or (kind == "exact" and existing)
            ):
                raise InvalidPolicy(
                    "Kuota kelas tidak valid.", reason_code="invalid_quota"
                )
            existing[kind] = n
    return tuple(
        ClassLimit(
            name,
            value.get("exact", value.get("min", 0)),
            value.get("exact", value.get("max")),
        )
        for name, value in values.items()
    )


def request(a: argparse.Namespace) -> RandomRequest | PhraseRequest:
    if a.mode == "phrase":
        return PhraseRequest(
            words=a.words,
            min_words=a.min_words,
            max_words=a.max_words,
            output_max_chars=a.max_output_length,
            separator=a.separator,
            capitalization=a.capitalization,
            wordlist_id=a.wordlist,
            minimum_bits=a.min_bits,
            strict=a.strict,
            target_bits=a.target_bits,
        )
    active = tuple(name for flag, name in FLAGS.items() if not getattr(a, "no_" + flag))
    required = (
        () if a.no_require else tuple(a.require_class) if a.require_class else None
    )
    return RandomRequest(
        length=a.length,
        min_length=a.min_length,
        max_length=a.max_length,
        alphabet=a.alphabet,
        class_limits=class_limits(a),
        forbidden_characters=a.forbid,
        exclude_ambiguous=a.exclude_ambiguous,
        required_classes=required,
        enabled_classes=active if len(active) != 4 else None,
        minimum_bits=a.min_bits,
        strict=a.strict,
        target_bits=a.target_bits,
    )


def explain(p: GenerationPlan) -> None:
    h = p.entropy
    unit = "kata" if p.mode == "phrase" else "karakter"
    target = "-" if p.target_bits is None else f"{p.target_bits:g}"
    margin = p.target_margin_bits
    target_margin = "-" if margin is None else f"{margin:+.2f}"
    print(
        f"{p.mode} | {p.effective_length} {unit} | pilihan {p.pool_size}\n"
        f"Dasar {h.baseline_bits:.2f} | penalti {h.constraint_penalty_bits:.2f} | "
        f"tambahan {h.randomization_bits:.2f}\n"
        f"Entropi {h.final_bits:.2f} bit ({p.strength}) | target {target} | "
        f"ambang {p.minimum_bits:g} | "
        f"{'diterima' if p.accepted else 'ditolak'}\n"
        f"Strategi {p.sampling_strategy} | margin minimum {p.minimum_margin_bits:+.2f} "
        f"bit | margin target {target_margin}",
        file=sys.stderr,
    )


def main(argv: Sequence[str] | None = None) -> int:
    a = build_parser().parse_args(argv)
    try:
        r = request(a)
        if a.explain_only:
            p = plan(r)
            explain(p)
            return 0 if p.accepted else 1
        result = generate(r)
        if a.show_entropy:
            explain(result.plan)
        print(result.value)
        return 0
    except PolicyError as exc:
        print(str(exc), file=sys.stderr)
        if exc.maximum_bits is not None:
            print(f"Maksimum {exc.maximum_bits:.2f} bit", file=sys.stderr)
        return 2 if isinstance(exc, InvalidPolicy) else 1
    except ResourceError as exc:
        print(str(exc), file=sys.stderr)
        return 3
    except Exception:
        print(
            "Generasi gagal. Periksa sumber acak dan berkas aplikasi.", file=sys.stderr
        )
        return 3
