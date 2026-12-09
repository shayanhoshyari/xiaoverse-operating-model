# /// script
# requires-python = ">=3.11"
# ///
"""Look up the HSK level of words, from the list in data/ (downloaded when missing).

    uv run level.py 选择 担心      print each word's level
    uv run level.py --check       compare the Level column of words.md with the list

Levels are those of HSK 3.0 as published in 2021, tagged `new-<n>` in the list. The list is
complete.json from github.com/drkameleon/complete-hsk-vocabulary, pinned to one commit; data/ is
not kept in git.
"""

import json
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" / "hsk-vocabulary.json"
WORDS = HERE.parents[2] / "words.md"
EDITION = "new-"
URL = (
    "https://raw.githubusercontent.com/drkameleon/complete-hsk-vocabulary/"
    "7ac65bf1a6387d35f1ade478906172a19311c7f9/complete.json"
)


def load() -> dict[str, str]:
    if not DATA.exists():
        DATA.parent.mkdir(exist_ok=True)
        urllib.request.urlretrieve(URL, DATA)
    levels = {}
    for entry in json.loads(DATA.read_text(encoding="utf-8")):
        for tag in entry["level"]:
            if tag.startswith(EDITION):
                levels[entry["simplified"]] = tag.removeprefix(EDITION)
    return levels


def check(levels: dict[str, str]) -> int:
    wrong = 0
    for line in WORDS.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.split("|")]
        # word rows only: the look-alike and parts tables have no status
        if len(cells) < 6 or cells[1] not in ("🔴", "🟡", "🟢"):
            continue
        hanzi, level = cells[2], cells[5]
        listed = levels.get(hanzi)
        if listed is None:
            print(f"{hanzi}\t{level or '-'}\tnot in the list")
        elif listed != level:
            print(f"{hanzi}\t{level or '-'}\tlist says {listed}")
            wrong += 1
    return 1 if wrong else 0


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    levels = load()
    if args == ["--check"]:
        return check(levels)
    for word in args:
        print(f"{word}\t{levels.get(word, 'not in the list')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
