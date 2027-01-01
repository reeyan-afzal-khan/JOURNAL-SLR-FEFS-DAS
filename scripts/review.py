"""Read the review workbook and turn it into the numbers used by the figures and the paper.

    python scripts/review.py      writes paper/data/facts.json and paper/data/studies.json

Derived columns (final rating, decisions, changes) are recomputed here from the
hand-coded columns, so the result does not depend on values cached by Excel.
"""
import json
import math
import statistics as st
from collections import Counter
from functools import lru_cache
from pathlib import Path

import pandas as pd

from year_letters import BIB, entries

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "DAS-SLR-Workbook.xlsx"
OUT = ROOT / "paper" / "data"

KEEP, AGAINST, FEWEST = 0.7, 0.5, 3      # rule on the "# Evidence" sheet


@lru_cache(maxsize=1)
def book():
    """All data sheets as text tables."""
    names = {"ident": "1 Identification", "screen": "2 Screening", "elig": "3 Eligibility", "inc": "4 Included", "evid": "5 Feature Evidence",
             "pairs": "6 Comparisons", "sens": "7 Sensitivity", "bench": "8 Benchmarks", "bands": "10 Source Bands", "sizes": "11 Model Sizes"}
    raw = pd.read_excel(BOOK, sheet_name=list(names.values()), dtype=object, keep_default_na=False, na_values=[""])
    d = {k: raw[v].dropna(how="all").copy() for k, v in names.items()}
    s = d["screen"]
    s["Final Rating"] = s["Rating 1st Round"].astype(float) + s["Rating 2nd Round"].astype(float)
    s["Decision"] = ["Include" if r >= 1.5 and pd.isna(c) else "Exclude" for r, c in zip(s["Final Rating"], s["Exclusion Code"])]
    e = d["elig"]
    qa = ["QA Objectives", "QA Methodology", "QA Limitations", "QA Findings"]
    e["QA Total"] = e[qa].astype(float).sum(axis=1, min_count=4)
    e["Decision"] = ["Not retrieved" if f == "Not retrieved" else "Exclude" if pd.notna(c) or not q >= 2.5 else "Include"
                     for f, c, q in zip(e["Full Text"], e["Exclusion Code"], e["QA Total"])]
    p = d["pairs"]
    for c in ("Value From", "Value To", "Size From", "Size To"):
        p[c] = pd.to_numeric(p[c])
    sign = p["Better"].map({"Higher": 1, "Lower": -1})
    p["Gain"] = ((p["Value To"] - p["Value From"]) * sign).round(4)
    p["Points"] = p["Metric"].str.contains(r"%|points")
    i = d["inc"]
    for c in ("Year", "Features Before", "Features After", "Parameters (M)", "Latency (ms)", "Accuracy (%)"):
        i[c] = pd.to_numeric(i[c])
    # the same short form as in the text, so that a figure and a citation can be matched
    works = entries(BIB.read_text(encoding="utf-8"))
    i["Label"] = ["{} ({}{})".format(works[k][1].replace("&", "and"), works[k][0]["year"], works[k][0].get("annotation", "")) for k in i["Citation Key"]]
    return d


def tokens(cell):
    return [t.strip() for t in str(cell).replace(";", ",").split(",")] if pd.notna(cell) else []


def split(cell):
    return [t.strip() for t in str(cell).split(";")] if pd.notna(cell) else []


def domains(cell):
    return [t.strip() for t in str(cell).split(", ")]


def wilson(k, n, z=1.96):
    """95% Wilson interval of a share, in percent."""
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(100 * (mid - half)), round(100 * (mid + half))


# the two studies that supply most of the comparisons; the results are also computed without them
INFLUENTIAL = ("khan2026event", "rahaman2026deep")
# evidence that does not test the family directly; left out in the sensitivity check
INDIRECT = {"Performance", "Physical", "Cost", "Design", "PCA loading", "Exploration"}


def scorecard(direct=False, without=()):
    """Direction-of-effect counts and the verdict for every feature family."""
    e = book()["evid"]
    e = e[~e["Citation Key"].isin(without)]
    if direct:
        e = e[~e["Evidence Type"].isin(INDIRECT)]
    out = []
    for fam, g in e.groupby("Feature Family", sort=False):
        c = Counter(g["Verdict"])
        n, k = len(g), g["Study ID"].nunique()
        pro, con = c["Supports"] / n, c["Against"] / n
        v = "Too few studies" if k < FEWEST else "Keep" if pro >= KEEP else "Discard first" if con >= AGAINST and con > pro else "Conditional"
        # findings that would have to be recoded before a "Keep" is lost
        slack = next(m for m in range(n + 1) if (c["Supports"] - m) / n < KEEP) if v == "Keep" else None
        areas = g.loc[g["Verdict"] == "Supports", "Application Domain"].nunique()
        out.append(dict(slack=slack, areas=int(g["Application Domain"].nunique()), areas_for=int(areas), family=fam, supports=c["Supports"], neutral=c["Neutral"], against=c["Against"], n=n, studies=k, share=pro, pct=round(100 * pro), interval=wilson(c["Supports"], n), verdict=v))
    rank = {"Keep": 0, "Conditional": 1, "Discard first": 2, "Too few studies": 3}
    return sorted(out, key=lambda r: (rank[r["verdict"]], -r["share"], -r["n"], r["family"]))


def by_study(frame):
    """One value per study: the median of its comparisons, in points, better being positive.

    Many comparisons can come from one paper. Taking one value from each keeps such a paper from
    weighing more. The interval is made of ranks of the study values and needs at least six of them.
    """
    v = sorted(float(x) for x in frame.groupby("Study ID")["Gain"].median())
    n, k = len(v), 0
    while 2 * sum(math.comb(n, j) for j in range(k + 1)) / 2 ** n <= .05:
        k += 1
    return dict(studies=n, median=round(st.median(v), 2), better=sum(x > 0 for x in v), same=sum(x == 0 for x in v), worse=sum(x < 0 for x in v),
                low=round(v[k - 1], 2) if k else None, high=round(v[n - k], 2) if k else None)


def verdicts_at(keep):
    """Verdicts when the bar for keeping a family is moved."""
    out = {}
    for r in scorecard():
        pro, con = r["supports"] / r["n"], r["against"] / r["n"]
        out[r["family"]] = "Too few studies" if r["studies"] < FEWEST else "Keep" if pro >= keep else "Discard first" if con >= AGAINST and con > pro else "Conditional"
    return out


def size_pairs(ratio=5):
    """A small beside a large network in every experiment that states size and score of several.

    Of all pairs that differ at least `ratio` times in size, the one with the highest mean score is taken,
    so neither the small nor the large side is favored. "own" marks a small network that the study proposes,
    "rival" a large one. Pairs are sorted by what was proposed: the small one, the large one, neither.
    """
    out = []
    for (key, data, metric), g in book()["sizes"].groupby(["Citation Key", "Data Set", "Metric"], sort=False):
        nets = [(float(r["Size"]), float(r["Score"]), r["Network"], r["Role"] == "Proposed") for _, r in g.iterrows()]
        two = [(s, l) for s in nets for l in nets if l[0] >= ratio * s[0]]
        if two:
            s, l = max(two, key=lambda p: (round(p[0][1] + p[1][1], 6), p[1][0] / p[0][0]))
            out.append(dict(key=key, data=data, metric=metric.split(" (")[0], unit=g["Size Unit"].iloc[0], small=s[2], small_size=s[0], small_score=s[1], large=l[2], large_size=l[0], large_score=l[1],
                            ratio=round(l[0] / s[0], 1), gain=round(s[1] - l[1], 2), own=s[3], rival=l[3]))
    return sorted(out, key=lambda r: (not r["own"], not r["rival"], -r["gain"]))


def cross(rows, cols, C=None):
    """Count studies in every pair of row and column values; both may be lists."""
    out = {}
    for r, c in zip(rows, cols):
        for a in r:
            for b in c:
                out.setdefault(a, Counter())[b] += 1
    return {k: dict(v.most_common()) for k, v in out.items()}


def facts():
    d = book()
    I, S, E, C, P = d["ident"], d["screen"], d["elig"], d["inc"], d["pairs"]
    pct = lambda n: round(100 * n / len(C))
    vc = lambda s: {str(k): int(v) for k, v in s.value_counts().items()}
    f = {"identified": len(I), "by_database": vc(I["Database"]), "duplicates": int((I["Duplicate"] == "Yes").sum()), "unique": int(I["Record ID"].nunique()),
         "closed": int(((I["Duplicate"] == "No") & (I["Open Access"] == "No")).sum()), "screened": len(S), "excluded_screening": int((S["Decision"] == "Exclude").sum()),
         "codes_screening": vc(S["Exclusion Code"].dropna()), "sought_db": int((S["Decision"] == "Include").sum()), "sought_other": int((E["Route"] == "Other methods").sum()),
         "sought": len(E), "not_retrieved": int((E["Full Text"] == "Not retrieved").sum()), "assessed": int((E["Full Text"] == "Retrieved").sum()),
         "excluded_fulltext": int((E["Decision"] == "Exclude").sum()), "codes_fulltext": vc(E["Exclusion Code"].dropna()), "included": len(C)}
    f["included_db"] = int(((E["Decision"] == "Include") & (E["Route"] == "Databases")).sum())
    f["years"] = {str(int(k)): int(v) for k, v in C["Year"].value_counts().sort_index().items()}
    for key, col in (("app", "Application Domain"), ("ftype", "Feature Type"), ("cat", "ML / DL Category"), ("model", "Model Family"), ("country", "Country"), ("venue", "Venue / Source"),
                     ("publisher", "Publisher"), ("reftype", "Reference Type"), ("avail", "Dataset Availability"), ("label", "Label Type"), ("level", "Validation Level"), ("rob", "Risk of Bias")):
        f[key] = vc(C[col])
        f[key + "_pct"] = {k: pct(v) for k, v in f[key].items()}
    f["domain"] = vc(pd.Series([t for c in C["Feature Domain"] for t in domains(c)]))
    f["selection"] = vc(pd.Series([t for c in C["Selection Class"] for t in split(c)]))
    f["with_selection"] = int((C["Selection Class"] != "None").sum())
    f["metrics"] = vc(pd.Series([t for c in C["Metric Groups"] for t in split(c)]))
    f["any_country"] = vc(pd.Series([t for c in C["All Countries"] for t in split(c)]))
    f["qa"] = {f"{k:.1f}": int(v) for k, v in E.loc[E["Decision"] == "Include", "QA Total"].value_counts().sort_index().items()}
    f["scorecard"] = scorecard()
    f["score"] = {r["family"]: r for r in f["scorecard"]}
    f["direct"] = {r["family"]: r for r in scorecard(direct=True)}
    f["direct_n"] = sum(r["n"] for r in f["direct"].values())
    f["verdict_changes"] = {k: [r["verdict"], f["direct"][k]["verdict"]] for k, r in f["score"].items() if k in f["direct"] and r["verdict"] != f["direct"][k]["verdict"]}
    f["refused"] = int(E["Retrieval Note"].fillna("").str.contains("refused|check").sum())
    f["multi_country"] = int(sum(len(split(c)) > 1 for c in C["All Countries"]))
    f["both_reported"] = int((C["Parameters (M)"].notna() & C["Latency (ms)"].notna()).sum())
    ok = E[E["Decision"] == "Include"]
    f["qa_items"] = {q[3:]: {f"{k:g}": int(v) for k, v in ok[q].astype(float).value_counts().items()} for q in ("QA Objectives", "QA Methodology", "QA Limitations", "QA Findings")}
    new = C["Model Family"].isin(["Transformer", "Self-supervised"])
    f["attention"], f["attention_recent"] = int(new.sum()), int((new & (C["Year"] >= 2025)).sum())
    sel, dom, one = [split(c) for c in C["Selection Class"]], [domains(c) for c in C["Feature Domain"]], lambda c: [[v] for v in C[c]]
    f["selection_uses"] = sum(len(x) for x in sel if x != ["None"])
    f["selection_twice"] = sum(len(x) > 1 for x in sel)
    f["selection_app"], f["selection_ftype"] = cross(sel, one("Application Domain")), cross(sel, one("Feature Type"))
    f["selection_by_app"] = []
    for app, n in C["Application Domain"].value_counts().items():
        used = Counter(t for c, a in zip(sel, C["Application Domain"]) if a == app for t in c if t != "None")
        k = int(((C["Application Domain"] == app) & (C["Selection Class"] != "None")).sum())
        best = max(used.values(), default=0)
        f["selection_by_app"].append(dict(app=app, n=int(n), used=k, pct=int(100 * k / n + .5), top=[t for t, v in used.most_common() if v == best], count=best))
    f["domain_ftype"], f["domain_app"] = cross(dom, one("Feature Type")), cross(dom, one("Application Domain"))
    f["level_ftype"], f["model_ftype"] = cross(one("Validation Level"), one("Feature Type")), cross(one("Model Family"), one("Feature Type"))
    strict = C[~C["Validation Level"].str.startswith("Level 1")]
    f["heldout"] = len(strict)
    f["strict_year"] = {str(int(k)): int(v) for k, v in strict["Year"].value_counts().sort_index().items()}
    f["two_sets"] = int(C["Benchmark"].fillna("").str.contains("BJTU|Tomasov").sum())
    f["ftype_year"] = cross(one("Year"), one("Feature Type"))
    f["ftype_year"] = {str(int(k)): v for k, v in sorted(f["ftype_year"].items())}
    f["institution"] = vc(C["Affiliation / Institute"])
    who = Counter(a.strip() for c in C["Authors"] for a in str(c).split(";"))
    f["authors"] = {k: v for k, v in who.most_common() if v >= 3}
    f["evidence_n"] = len(d["evid"])
    # the two most influential studies: what they supply, and what changes without them
    e, q = d["evid"], P[~P["Citation Key"].isin(INFLUENTIAL) & P["Points"]]
    f["influential"] = dict(findings=int(e["Citation Key"].isin(INFLUENTIAL).sum()), pairs=int(P["Citation Key"].isin(INFLUENTIAL).sum()),
                    changed={r["family"]: r["verdict"] for r in scorecard(without=INFLUENTIAL) if r["verdict"] != f["score"][r["family"]]["verdict"]},
                    median={k: round(g["Gain"].median(), 2) for k, g in q.groupby("Comparison")}, n={k: len(g) for k, g in q.groupby("Comparison")})
    a = C["Accuracy (%)"].dropna()
    f["accuracy"] = dict(n=len(a), median=round(a.median(), 1), ge95=int((a >= 95).sum()), ge98=int((a >= 98).sum()))
    f["code"], f["fields"] = int((C["Code Shared"] == "Yes").sum()), C.shape[1] - 1      # without the label added in book()
    f["evidence_studies"] = int(d["evid"]["Study ID"].nunique())
    f["pairs_n"], f["pairs_studies"] = len(P), int(P["Study ID"].nunique())
    f["pairs"] = {}
    for k, g in P.groupby("Comparison"):
        x = [float(v) for v in g.loc[g["Points"], "Gain"]]
        f["pairs"][k] = dict(n=len(g), points=len(x), studies=int(g["Study ID"].nunique()), better=int((g["Gain"] > 0).sum()), same=int((g["Gain"] == 0).sum()), worse=int((g["Gain"] < 0).sum()),
                             median=round(st.median(x), 2) if x else None, low=min(x) if x else None, high=max(x) if x else None)
    f["by_study"] = {k: by_study(g) for k, g in P[P["Points"]].groupby("Comparison")}
    f["moved_bar"] = {f"{100 * t:.0f}": {k: v for k, v in verdicts_at(t).items() if v != f["score"][k]["verdict"]} for t in (.6, .65, .75, .8)}
    geo = [split(c) for c in C["Geo-Discipline"]]
    ground = pd.Series([g != ["None"] for g in geo], index=C.index)
    strictly = ~C["Validation Level"].str.startswith("Level 1")
    f["geo_n"], f["geo_strict"], f["rest_strict"] = int(ground.sum()), int((ground & strictly).sum()), int((~ground & strictly).sum())
    f["geo_twice"] = sum(len(g) > 1 for g in geo)
    f["geo"] = {}
    for t, n in Counter(t for g in geo for t in g if t != "None").most_common():
        m = pd.Series([t in g for g in geo], index=C.index)
        f["geo"][t] = dict(n=n, strict=int((m & strictly).sum()), public=int((m & (C["Dataset Availability"] == "Public")).sum()), **{k.lower(): int((m & (C["Feature Type"] == k)).sum()) for k in ("Handcrafted", "Learned", "Hybrid")})
    cut = C.dropna(subset=["Features Before", "Features After"])
    r = 1 - cut["Features After"] / cut["Features Before"]
    f["cut_n"], f["cut_median"], f["cut_low"], f["cut_high"] = len(cut), round(100 * r.median()), round(100 * r.min()), round(100 * r.max(), 1)
    f["params_reported"] = int(C["Parameters (M)"].notna().sum())
    two = size_pairs()
    tally = lambda rows: dict(n=len(rows), studies=len({r["key"] for r in rows}), better=sum(r["gain"] > 0 for r in rows), same=sum(r["gain"] == 0 for r in rows), worse=sum(r["gain"] < 0 for r in rows),
                              median=round(st.median(r["gain"] for r in rows), 2), low=min(r["gain"] for r in rows), high=max(r["gain"] for r in rows), held=sum(r["gain"] >= 0 for r in rows), worst=abs(min(r["gain"] for r in rows)))
    f["sizes"] = dict(networks=len(d["sizes"]), studies=int(d["sizes"]["Study ID"].nunique()), pairs=two, all=tally(two), own=tally([r for r in two if r["own"]]), other=tally([r for r in two if not r["own"]]),
                      neither=tally([r for r in two if not r["own"] and not r["rival"]]))
    f["latency_reported"] = int(C["Latency (ms)"].notna().sum())
    f["bjtu"] = int(C["Benchmark"].fillna("").str.contains("BJTU").sum())
    f["tomasov"] = int(C["Benchmark"].fillna("").str.contains("Tomasov").sum())
    return f


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f = facts()
    (OUT / "facts.json").write_text(json.dumps(f, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    cols = {"Study ID": "id", "Citation Key": "key", "Label": "label", "Year": "year", "Application Domain": "app", "Specific DAS Task": "task", "Feature Domain": "domain", "Specific Features Used": "features",
            "Feature Type": "ftype", "Feature Selection / Reduction Method": "selection", "Selected Feature Count / Reduction Ratio": "count", "Model Variant / Architecture": "model", "ML / DL Category": "cat",
            "Validation Level": "level", "Risk of Bias": "rob", "Best Reported Result": "best", "Dataset Availability": "avail", "Selection Class": "sclass", "Country": "country"}
    rows = book()["inc"][list(cols)].rename(columns=cols).astype(object)
    rows = rows.where(rows.notna(), "")
    rows["year"] = rows["year"].astype(int)
    (OUT / "studies.json").write_text(json.dumps(rows.to_dict("records"), ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"facts.json: {f['identified']} records, {f['screened']} screened, {f['included']} included")


if __name__ == "__main__":
    main()
