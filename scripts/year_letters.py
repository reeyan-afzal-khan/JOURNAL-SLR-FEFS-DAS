"""Give works that look the same in the text a letter after the year: Zhang et al. (2026a), (2026b).

    python -X utf8 scripts/year_letters.py           write the letters into paper/references.bib
    python -X utf8 scripts/year_letters.py --check   only say whether they are right

The letter is stored in the field "annotation" and printed by paper/geodata-and-ai.csl. Run this
after adding a reference. Only works that the paper cites are counted.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BIB = ROOT / "paper/references.bib"
ENTRY = re.compile(r"(?ms)^@(\w+)\{([^,\s]+),\n(.*?)\n\}")


def entries(text):
    """key -> (fields, short form of the authors, full form used for sorting)"""
    out = {}
    for _, key, body in ENTRY.findall(text):
        f = dict(re.findall(r"(?m)^\s*([\w-]+)\s*=\s*\{(.*)\},?\s*$", body))
        people = [p.strip("{} ") for p in f["author"].split(" and ")]
        last = [p.split(",")[0].strip("{} ") for p in people]
        short = last[0] if len(last) == 1 else f"{last[0]} & {last[1]}" if len(last) == 2 else f"{last[0]} et al."
        out[key] = (f, short, "; ".join(people).casefold())
    return out


def cited_keys(known):
    text = "".join(p.read_text(encoding="utf-8") for p in sorted((ROOT / "paper/sections").glob("*.typ")))
    found = set(re.findall(r"@([a-z]+\d{4}[a-z]+)\b", text)) | set(re.findall(r'(?:#by\("|cite\(<)([a-z]+\d{4}[a-z]+)', text))
    found |= {r["key"] for r in json.loads((ROOT / "paper/data/studies.json").read_text(encoding="utf-8"))}
    return found & set(known)


def letters(known, cited):
    groups = defaultdict(list)
    for k in cited:
        f, short, full = known[k]
        groups[(short, f["year"])].append((full, f["title"].strip("{} ").casefold(), k))
    return {k: chr(97 + i) for g in groups.values() if len(g) > 1 for i, (_, _, k) in enumerate(sorted(g))}


def apply(text):
    known = entries(text)
    want = letters(known, cited_keys(known))

    def one(m):
        typ, key, body = m.groups()
        body = re.sub(r"(?m)^\s*annotation\s*=.*\n?", "", body).rstrip()
        if key in want:
            body = re.sub(r"(?m)^(\s*year\s*=\s*\{\d{4}\},)$", lambda y: y.group(1) + "\n  annotation = {%s}," % want[key], body, count=1)
        return f"@{typ}{{{key},\n{body}\n}}"
    return ENTRY.sub(one, text), want


def main():
    old = BIB.read_text(encoding="utf-8")
    new, want = apply(old)
    if "--check" in sys.argv:
        print("letters after the years are right" if new == old else "letters are out of date; run scripts/year_letters.py")
        sys.exit(new != old)
    if new != old:
        BIB.write_text(new, encoding="utf-8", newline="\n")
    print(f"{len(want)} works carry a letter after the year")


if __name__ == "__main__":
    main()
