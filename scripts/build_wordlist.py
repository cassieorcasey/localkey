"""Rebuild from an offline copy of the official dice table."""

import hashlib
import itertools
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "src/localkey/data/wordlists"
SOURCE = "addd35536511597a02fa0a9ff1e5284677b8883b83e986e43f15a3db996b903e"
CHANGES = {
    "drop-down": "dropdown",
    "felt-tip": "felttip",
    "t-shirt": "tshirt",
    "yo-yo": "yoyotoy",
}


def build(source: Path) -> None:
    raw = source.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != SOURCE:
        raise ValueError("Unexpected EFF table (LF)")
    words = []
    for dice, row in zip(
        itertools.product("123456", repeat=5),
        raw.decode("ascii").splitlines(),
        strict=True,
    ):
        code, original = row.split("\t")
        word = CHANGES.get(original, original)
        if code != "".join(dice) or not re.fullmatch("[a-z]+", word):
            raise ValueError("Invalid row")
        words.append(word)
    if len(set(words)) != 7776:
        raise ValueError("Collision")
    data = ("\n".join(words) + "\n").encode()
    meta = dict(
        wordlist_id="eff",
        source_url="https://www.eff.org/files/2016/07/18/eff_large_wordlist.txt",
        source_version="2016-07-18",
        license="CC-BY-4.0",
        source_sha256_lf=SOURCE,
        sha256=hashlib.sha256(data).hexdigest(),
        word_count=len(words),
        max_word_length=max(map(len, words)),
        changes=CHANGES,
    )
    (ROOT / "eff.txt").write_bytes(data)
    (ROOT / "metadata.json").write_bytes((json.dumps(meta, indent=2) + "\n").encode())


if __name__ == "__main__":
    build(Path(sys.argv[1]))
