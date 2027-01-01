"""Check that the data files, the workbook, the figures and the paper agree.

    python -X utf8 scripts/verify.py      exit code 1 when a check fails

Seven independent parts run side by side:
  data        CSV files against the numbered sheets, keys between the sheets
  formulas    every formula of the workbook has a value and none is an error
  boards      dashboard sheets against counts computed from the coded columns
  text        sentences with counts, citations, figures, tables and the numbers in the PRISMA checklist
  build       the paper compiles without warnings and nothing runs off a page
  submission  the files for the journal say the same as the paper and name nobody
  features    the twelve starting features keep their values when the settings of the unit change
"""
import json
import re
import subprocess
import sys
import tempfile
import time
import zlib
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
BOOK = ROOT / "DAS-SLR-Workbook.xlsx"
PAPER = ROOT / "paper"
WORDS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
         "seventeen eighteen nineteen twenty").split()
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60}


# ---------------------------------------------------------------- data files

CSV = {"1_identification": "1 Identification", "2_screening": "2 Screening", "3_eligibility": "3 Eligibility", "4_included": "4 Included",
       "5_feature_evidence": "5 Feature Evidence", "6_comparisons": "6 Comparisons", "7_sensitivity": "7 Sensitivity",
       "8_benchmarks": "8 Benchmarks", "10_source_bands": "10 Source Bands", "11_model_sizes": "11 Model Sizes", "search_strings": "Search Strings", "codebook": "Codebook",
       "prisma_checklist": "PRISMA Checklist"}


def same(a, b):
    a, b = ("" if x is None else str(x).strip() for x in (a, b))
    if a == b:
        return True
    try:
        return abs(float(a) - float(b)) < 1e-9
    except ValueError:
        return a.replace("\r", "") == b.replace("\r", "")


def data():
    import csv
    import openpyxl
    wb = openpyxl.load_workbook(BOOK, data_only=True, read_only=True)
    out, table = [], {}
    for name, sheet in CSV.items():
        with open(ROOT / "data" / f"{name}.csv", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        table[name] = rows
        it = wb[sheet].iter_rows(values_only=True)
        head = [str(h) for h in next(it)]
        cells = [r for r in it if any(c is not None for c in r)]
        shared = [h for h in rows[0] if h in head]
        bad = sum(not same(r[h], c[head.index(h)]) for r, c in zip(rows, cells) for h in shared)
        out.append((f"{name}.csv equals sheet '{sheet}'", len(rows) == len(cells) and not bad and len(shared) >= len(rows[0]) - 1,
                    f"{len(rows)} rows, {len(shared)} columns" + (f", {bad} cells differ" if bad else "")))
    inc = {r["Study ID"]: r["Citation Key"] for r in table["4_included"]}
    for name in ("5_feature_evidence", "6_comparisons", "8_benchmarks", "10_source_bands", "11_model_sizes"):
        lost = {r["Study ID"] for r in table[name] if inc.get(r["Study ID"]) != r["Citation Key"]}
        out.append((f"{name} refers to included studies", not lost, ", ".join(sorted(lost)) or f"{len({r['Study ID'] for r in table[name]})} studies"))
    near = lambda a, b, tol: abs(a - b) <= tol * max(a, b)
    nets = [(r["Citation Key"], float(r["Size"]), float(r["Score"])) for r in table["11_model_sizes"]]
    seen = [(r["Citation Key"], r["From"], r["Size From"], r["Value From"]) for r in table["6_comparisons"] if r["Size Unit"] == "params"]
    seen += [(r["Citation Key"], r["To"], r["Size To"], r["Value To"]) for r in table["6_comparisons"] if r["Size Unit"] == "params"]
    seen += [(r["Citation Key"], r["Model"], r["Parameters"], r["Accuracy (%)"]) for r in table["8_benchmarks"] if r["Model"] not in ("SVM", "Random forest")]
    seen = [r for r in seen if "ensemble" not in r[1].lower()]      # an ensemble with classical models has no row among the networks
    listed = {k for k, *_ in nets}
    odd = [f"{k}, {what}" for k, what, size, score in seen if size and score and k in listed and not any(k == n and near(float(size), s, .003) and abs(float(score) - v) < .006 for n, s, v in nets)]
    out.append(("sizes and scores of networks are the same on sheets 6, 8 and 11", not odd, "; ".join(odd[:4]) or f"{len(nets)} networks"))
    keys = list(inc.values())
    out.append(("study keys are unique", len(set(keys)) == len(keys), f"{len(keys)} keys"))
    return out


# ------------------------------------------------------------------ formulas

def formulas():
    import openpyxl
    live = openpyxl.load_workbook(BOOK, read_only=True)
    kept = openpyxl.load_workbook(BOOK, read_only=True, data_only=True)
    n, wrong, empty = 0, [], []
    for ws in live.worksheets:
        for i, (a, b) in enumerate(zip(ws.iter_rows(values_only=True), kept[ws.title].iter_rows(values_only=True)), 1):
            for j, x in enumerate(a):
                if isinstance(x, str) and x.startswith("="):
                    n += 1
                    v = b[j] if j < len(b) else None
                    if isinstance(v, str) and v.startswith("#"):
                        wrong.append(f"{ws.title}!R{i}C{j + 1} {v}")
                    elif v is None:
                        empty.append(f"{ws.title}!R{i}C{j + 1}")
    # a formula that returns "" is stored without a value, so only a high share points to a missing recalculation
    return [("no formula returns an error", not wrong, "; ".join(wrong[:5]) or f"{n} formulas"),
            ("workbook has been recalculated", len(empty) < 0.2 * n, f"{len(empty)} formulas show an empty cell")]


# ---------------------------------------------------------------- dashboards

def stacked(ws):
    """Rows by their first cell. The second dictionary holds names that come up a second time."""
    out = [{}, {}, {}]
    for r in ws.iter_rows(values_only=True):
        if r and r[0] is not None:
            next(d for d in out if str(r[0]) not in d or d is out[-1])[str(r[0])] = r
    return out


def boards():
    import openpyxl
    import review
    f = json.loads(json.dumps(review.facts(), ensure_ascii=False))
    old = json.loads((PAPER / "data" / "facts.json").read_text(encoding="utf-8"))
    out = [("facts.json is up to date", f == old, ", ".join(k for k in f if f[k] != old.get(k)) or f"{len(f)} entries")]
    wb = openpyxl.load_workbook(BOOK, data_only=True, read_only=True)
    pairs = [("# Domain", "app"), ("# Country", "country"), ("# Publisher", "publisher"), ("# Reference Type", "reftype"), ("# Techniques", "model"),
             ("# Metrics", "metrics"), ("# Setup", "level"), ("# Setup", "avail"), ("# Features", "domain"), ("# Years", "years"), ("# Databases", "by_database")]
    for sheet, key in pairs:
        seen = {}
        for r in wb[sheet].iter_rows(values_only=True):
            if len(r) > 1 and r[0] is not None and isinstance(r[1], (int, float)):
                seen.setdefault(str(r[0]), r[1])
        hit = {k: v for k, v in f[key].items() if k in seen}
        bad = [f"{k}: {seen[k]} instead of {v}" for k, v in hit.items() if seen[k] != v]
        out.append((f"{sheet} agrees on {key}", hit and not bad, "; ".join(bad[:4]) or f"{len(hit)} of {len(f[key])} values shown"))
    seen, moved, _ = stacked(wb["# Evidence"])
    bad = [s["family"] for s in f["scorecard"] if s["family"] not in seen or tuple(seen[s["family"]][1:6]) != (s["supports"], s["neutral"], s["against"], s["n"], s["studies"])]
    said = [s["family"] for s in f["scorecard"] if s["verdict"].lower() not in " ".join(str(c).lower() for c in seen.get(s["family"], ()))]
    out.append(("# Evidence agrees on findings and verdicts", not bad and not said, ", ".join(bad + said) or f"{len(f['scorecard'])} families"))
    bad = []
    for s in f["scorecard"]:
        for bar, column in (("60", 1), ("65", 2), ("75", 4), ("80", 5)):
            want = f["moved_bar"][bar].get(s["family"], s["verdict"])
            if s["family"] not in moved or not want.startswith(str(moved[s["family"]][column])):
                bad.append(f"{s['family']} at {bar}%")
    out.append(("# Evidence agrees on the verdicts at other bars", not bad, ", ".join(bad[:4]) or "60, 65, 75 and 80%"))
    seen, one, _ = stacked(wb["# Comparisons"])
    bad = [k for k, p in f["pairs"].items() if tuple(seen.get(k, (0,) * 5)[1:5]) != (p["n"], p["better"], p["same"], p["worse"])]
    out.append(("# Comparisons agrees on counts", not bad, ", ".join(bad) or f"{len(f['pairs'])} kinds"))
    near = lambda x, y: (y is None and x == "-") or (isinstance(x, (int, float)) and y is not None and abs(x - y) < .006)
    bad = [k for k, p in f["by_study"].items() if k not in one or not all(near(x, p[h]) for x, h in zip(one[k][1:8], ("studies", "median", "better", "same", "worse", "low", "high")))]
    out.append(("# Comparisons agrees on the values per study", not bad, ", ".join(bad) or f"{len(f['by_study'])} kinds"))
    seen = stacked(wb["# Geo"])[0]
    bad = [k for k, g in f["geo"].items() if k not in seen or (seen[k][1], seen[k][6] + seen[k][7], seen[k][8]) != (g["n"], g["strict"], g["public"])]
    out.append(("# Geo agrees on studies, tests and data", not bad, ", ".join(bad) or f"{len(f['geo'])} groups"))
    steps = {"Records identified": "identified", "Duplicates removed": "duplicates", "Unique records": "unique", "Removed before screening: not open access": "closed",
             "Records screened on title and abstract": "screened", "Excluded at screening": "excluded_screening", "Reports sought from databases": "sought_db",
             "Reports sought from other methods": "sought_other", "Reports not retrieved": "not_retrieved", "Full texts assessed": "assessed",
             "Excluded after full-text reading": "excluded_fulltext", "Studies included": "included"}
    column = lambda sheet: [(str(r[0]), r[1]) for r in wb[sheet].iter_rows(values_only=True) if r and r[0] is not None]
    seen = dict(column("# PRISMA"))
    bad = [f"{k}: {seen.get(k)} instead of {f[v]}" for k, v in steps.items() if seen.get(k) != f[v]]
    out.append(("# PRISMA agrees on every step", not bad, "; ".join(bad[:4]) or f"{len(steps)} steps"))
    seen = dict(column("# Ratings"))
    want = {**f["codes_screening"], "Total": f["screened"], "Rating below 1.5 only": f["excluded_screening"] - sum(f["codes_screening"].values())}
    bad = [f"{k}: {seen.get(k)} instead of {v}" for k, v in want.items() if seen.get(k) != v]
    out.append(("# Ratings agrees on the reasons for exclusion", not bad, "; ".join(bad[:4]) or f"{len(want)} values"))
    eqa = column("# E&QA")
    totals, want = [v for k, v in eqa if k == "Total"], [f["included"], f["not_retrieved"], f["excluded_fulltext"]]
    codes = {c: sum(v for k, v in eqa if k.startswith(c + ": ")) for c in f["codes_fulltext"]}
    out.append(("# E&QA agrees on the full-text stage", totals == want and codes == f["codes_fulltext"], f"totals {totals}, should be {want}"))
    seen = dict(column("# Techniques"))
    bad = [f"{k}: {seen.get(k)} instead of {v}" for k, v in f["selection"].items() if seen.get(k) != v]
    out.append(("# Techniques agrees on selection", not bad, "; ".join(bad[:4]) or f"{len(f['selection'])} values"))
    flow = [("screened minus excluded equals sought", f["screened"] - f["excluded_screening"], f["sought_db"]),
            ("identified minus duplicates minus closed equals screened", f["identified"] - f["duplicates"] - f["closed"], f["screened"]),
            ("sought minus not retrieved equals assessed", f["sought_db"] + f["sought_other"] - f["not_retrieved"], f["assessed"]),
            ("assessed minus excluded equals included", f["assessed"] - f["excluded_fulltext"], f["included"])]
    return out + [(n, a == b, f"{a}") for n, a, b in flow]


# --------------------------------------------------------------- paper text

def fold(t):
    """Lower case without spaces, hyphens and markup, so that wording is compared and layout is not."""
    return re.sub(r"[\s\-_*~\\]", "", t).lower()


def number(t):
    t = t.lower().rstrip(".,")
    if t in WORDS:
        return WORDS.index(t)
    for w, v in TENS.items():
        if t.startswith(w):
            return v + (WORDS.index(t[len(w):]) if t[len(w):] in WORDS else 0)
    return float(t.replace(",", ""))


def claims(f, bands, inc):
    """Sentences of the paper with the values they must hold."""
    s, p, one = f["score"], f["pairs"], f["by_study"]
    band, code, space = (s[k] for k in ("Band energy in the source band", "Learned compact code", "Spatial and cross-channel context"))
    out_band, phase = s["Sub-bands outside the source band"], s["Phase components"]
    verdict = [x["verdict"] for x in f["scorecard"]]
    count = lambda v: verdict.count(v)
    med = lambda k, src=None: round(abs((src or {a: b["median"] for a, b in p.items()})[k]) + 1e-9, 1)
    lv = [f["level"][k] for k in sorted(f["level"])]
    sel, dom, mod, yr, geo, app = f["selection"], f["domain"], f["model"], f["years"], f["geo"], f["app"]
    no = f["selection_ftype"]["None"]
    areas = len(app)
    new, sub, big = "Transfer to new data", "Feature selection", f["influential"]
    same = lambda *v: v[0] if len(set(v)) == 1 else -1          # one word in the text stands for several counts
    made = lambda a: [r["Feature Type"] for r in inc if r["Application Domain"] == a]
    thin = [app[k] for k in ("Wells", "Marine and submarine", "Industrial machinery", "Structures and tunnels")]
    untested = [geo[k] for k in ("Tunnels", "Track bed")]
    two, own, other, fair = (f["sizes"][k] for k in ("all", "own", "other", "neither"))
    tenth = lambda x: round(abs(x) + 1e-9, 1)
    nine = ("Band or mode choice", "Handcrafted vs learned", "Spatial context", "Feature fusion", "Projection or compression", "Model compression", "Transformer vs smaller model", sub, new)
    encoders = sorted(float(r["Parameters (M)"]) for r in inc if r["Parameters (M)"] and r["Model Family"] == "Self-supervised")[-2:]
    met = [f["heldout"], f["cut_n"], f["params_reported"], f["metrics"]["F1 score"], f["metrics"]["False or nuisance alarms"], f["latency_reported"], f["avail"]["Public"], f["code"]]
    return [
        ("we identified {} records and included {} open-access studies from {} to {}, {} of them on questions about the ground", [f["identified"], f["included"], 2020, 2026, f["geo_n"]]),
        ("we coded {} findings on {} feature families and {} comparisons", [f["evidence_n"], len(verdict), f["pairs_n"]]),
        ("{} families are worth keeping: energy in the frequency band of the source ({} of {} findings in support) and spatial context across channels ({} of {})",
         [count("Keep"), band["supports"], band["n"], space["supports"], space["n"]]),
        ("Sub-bands outside the source band can be discarded first ({} of {} against)", [out_band["against"], out_band["n"]]),
        ("raised the score in {} of {} comparisons, while selecting a feature subset cost a median of {} points", [p["Band or mode choice"]["better"], p["Band or mode choice"]["n"], med(sub)]),
        ("Small networks designed for the task stayed within {} points of networks at least five times their size; small baselines lost in {} of {} pairs", [tenth(own["low"]), other["worse"], other["n"]]),
        ("only {} studies test on separate recordings", [f["heldout"]]),
        ("fell by a median of {} points on new data", [med(new)]),
        ("{} studies use a transformer or self-supervised pre-training, and {} of them appeared in 2025 or 2026", [f["attention"], f["attention_recent"]]),
        ("a review of {} open-access studies from 2020 to 2026 in {} application areas, {} of them on questions about the ground", [f["included"], areas, f["geo_n"]]),
        ("built from {} coded findings, that sorts {} feature families", [f["evidence_n"], len(verdict)]),
        ("a set of {} before-and-after comparisons", [f["pairs_n"]]),
        ("our count across {} areas agrees", [areas]),
        ("The two rounds returned {} records, {} of them duplicates", [f["identified"], f["duplicates"]]),
        ("That rule removed {} of the {} unique records", [f["closed"], f["unique"]]),
        ("The remaining {} titles and abstracts", [f["screened"]]),
        ("This step excluded {} records, {} of them because", [f["excluded_screening"], f["codes_screening"]["EC2"]]),
        ("Screening left {} reports, and reference lists and hand searching added {}", [f["sought_db"], f["sought_other"]]),
        ("We obtained the full text of {} of these {}", [f["assessed"], f["sought"]]),
        ("The other {} could not be retrieved, {} of them because the host asks for proof", [f["not_retrieved"], f["refused"]]),
        ("Size and score of at least two networks are stated in {} studies, for {} networks in all", [f["sizes"]["studies"], f["sizes"]["networks"]]),
        ("with a list of {} networks whose size and score are both stated", [f["sizes"]["networks"]]),
        ("After {} exclusions, {} studies remained; {} of them scored 4.0 and {} scored 3.5", [f["excluded_fulltext"], f["included"], f["qa"]["4.0"], f["qa"]["3.5"]]),
        ("we filled {} fields", [f["fields"]]),
        ("This gave {} findings from {} studies", [f["evidence_n"], f["evidence_studies"]]),
        ("We extracted {} pairs from {} studies", [f["pairs_n"], f["pairs_studies"]]),
        ("Output grew from {} studies in 2020 to {} in 2026", [yr["2020"], yr["2026"]]),
        ("Industrial machinery, structures, marine cables and wells have {} to {} studies each, so", [min(thin), max(thin)]),
        ("[Industrial machinery, structures, marine cables and wells have {} to {} studies each]", [min(thin), max(thin)]),
        ("{} of the {} studies ask something of the ground", [f["geo_n"], f["included"]]),
        ("Buried pipelines and cables come first ({}), then earthquakes and other geophysical signals ({}), wells and storage sites ({}), belt conveyors ({}) and rockfall ({}). Tunnels, the track bed and marine cables have {} each",
         [*(geo[k]["n"] for k in ("Buried pipelines and cables", "Geophysics", "Wells and storage", "Mining and bulk handling", "Rockfall")), same(*(geo[k]["n"] for k in ("Tunnels", "Track bed", "Marine cables")))]),
        ("All {} studies on structures and tunnels and {} of the {} on industrial machinery use handcrafted ones",
         [same(app["Structures and tunnels"], made("Structures and tunnels").count("Handcrafted")), made("Industrial machinery").count("Handcrafted"), app["Industrial machinery"]]),
        ("When every affiliation is counted, {} studies involve an institution in mainland China", [f["any_country"]["China"]]),
        ("only {} studies test their model on another day, site, array or data set", [lv[2]]),
        ("Data can be downloaded for {} studies. Another {} offer it on request, {} state that it cannot be shared, and {} say nothing",
         [f["avail"][k] for k in ("Public", "On request", "Not available", "Not stated")]),
        ("handcrafted pipelines still make up {} of the {} studies from 2026", [f["ftype_year"]["2026"]["Handcrafted"], yr["2026"]]),
        ("{} studies use spectral features", [dom["Frequency"]]),
        ("The {} studies with cepstral inputs", [dom["Cepstral"]]),
        ("Among the {} studies that use them, the gain sits in a few sub-bands", [dom["Wavelet"]]),
        ("{} studies compute such descriptors, and {} pass the whole time–distance window", [dom["Spatial"], dom["Spatiotemporal image"]]),
        ("{} studies use a convolutional neural network (CNN) as the main model", [mod["CNN"]]),
        ("{} studies rest on long short-term memory", [mod["CNN + recurrent"] + mod["Recurrent network"]]),
        ("{} studies build on a Transformer", [mod["Transformer"]]),
        ("Self-supervised models ({} studies)", [mod["Self-supervised"]]),
        ("{} studies give a model designed and learned features together", [f["ftype"]["Hybrid"]]),
        ("Joining domains helped in {} of {} comparisons, with a median gain of {} points", [p["Feature fusion"]["better"], p["Feature fusion"]["n"], med("Feature fusion")]),
        ("Fewer than half of the studies ({} of {}) report any step", [f["with_selection"], f["included"]]),
        ("{} of the {} handcrafted studies include such a step, but only {} of the {} learned ones",
         [f["ftype"]["Handcrafted"] - no["Handcrafted"], f["ftype"]["Handcrafted"], f["ftype"]["Learned"] - no["Learned"], f["ftype"]["Learned"]]),
        ("{} give the number of inputs before and after", [f["cut_n"]]),
        ("The median cut is {}%", [f["cut_median"]]),
        ("{} studies choose a frequency band, a set of channels or one decomposed mode", [sel["Band, channel or mode choice"]]),
        ("choosing a band or a mode raised the score in {} of {} comparisons", [p["Band or mode choice"]["better"], p["Band or mode choice"]["n"]]),
        ("of {} comparisons, {} improved, {} got worse", [p["Projection or compression"][k] for k in ("n", "better", "worse")]),
        ("{} studies compress the model itself", [sel["Model compression"]]),
        ("{} of the {} studies that compress a network work on pipelines and cables", [f["selection_app"]["Model compression"]["Pipelines and cables"], sel["Model compression"]]),
        ("{} studies ask the network what it used", [sel["Masking or token study"]]),
        ("{} studies appear in more than one row", [f["selection_twice"]]),
        ("In {} of {} comparisons of a feature subset with the full set, the subset lost, and the median cost was {} points", [p[sub]["worse"], p[sub]["n"], med(sub)]),
        ("{} of the {} come from our own study", [p[sub]["n"] - big["n"][sub], p[sub]["n"]]),
        ("without them the median cost is {} points", [med(sub, big["median"])]),
        ("against each of the {} feature families. {} families pass the bar for keeping, {} should be discarded first, {} depend on the case, and {} have too few studies",
         [len(verdict), count("Keep"), count("Discard first"), count("Conditional"), count("Too few studies")]),
        ("That left {} findings", [f["direct_n"]]),
        ("{} verdicts moved", [len(f["verdict_changes"])]),
        ("with {} of {} direct findings in its favor", [f["direct"]["Learned compact code"]["supports"], f["direct"]["Learned compact code"]["n"]]),
        ("{} of {} findings support it. The reason is physical", [band["supports"], band["n"]]),
        ("{} of the {} end at {} Hz or below, and {} at {} Hz or below", [sum(b <= 100 for b in bands), len(bands), 100, sum(b <= 10 for b in bands), 10]),
        ("{} of {} findings support it, and they come from {} application areas", [space["supports"], space["n"], space["areas_for"]]),
        ("{} of {} findings speak against them and none in their favor", [out_band["against"], out_band["n"]]),
        ("Median change −{} points", [med("Projection or compression")]),
        ("PRISMA flow diagram from {} records to {} included studies", [f["identified"], f["included"]]),
        ("(a median of {} points), followed by learned instead of handcrafted features ({}), spatial context ({}) and feature fusion ({})",
         [med(k) for k in ("Band or mode choice", "Handcrafted vs learned", "Spatial context", "Feature fusion")]),
        ("Selecting a subset cost {} points, and testing on data from elsewhere cost {}", [med(sub), med(new)]),
        ("for {} of the nine choices the interval leaves out zero", [sum(one[k]["low"] is not None and (one[k]["low"] > 0 or one[k]["high"] < 0) for k in nine)]),
        ("Learned features still scored lower in {} of the {} studies", [one["Handcrafted vs learned"]["worse"], one["Handcrafted vs learned"]["studies"]]),
        ("Subset selection rests on {} studies, too few for an interval", [one[sub]["studies"] if one[sub]["low"] is None else -1]),
        ("{} pairs from {} studies. The small network was better in {}, equal in {} and worse in {}, and the median difference is {} points in favor of the larger one",
         [two["n"], two["studies"], two["better"], two["same"], two["worse"], tenth(two["median"]) if two["median"] < 0 else -1]),
        ("it won or tied {} of {} pairs and never lost by more than {} points", [own["held"], own["n"], tenth(own["low"])]),
        ("it lost {} of {}, by a median of {} points and once by {}", [other["worse"], other["n"], tenth(other["median"]), other["worst"]]),
        ("The {} pairs from studies that proposed neither network are the fairest test, and there the larger one won {} times, by a median of {} points", [fair["n"], fair["worse"], tenth(fair["median"])]),
        ("won or tied {} of {} pairs against networks up to about {} times larger and never fell more than {} points behind", [own["held"], own["n"], round(max(r["ratio"] for r in f["sizes"]["pairs"]), -3), tenth(own["low"])]),
        ("served only as a baseline lost {} of {}", [other["worse"], other["n"]]),
        ("Of the {} studies that state an accuracy, {} reach at least 95%, and the median is {}%", [f["accuracy"]["n"], f["accuracy"]["ge95"], f["accuracy"]["median"]]),
        ("In {} studies the test data were drawn at random", [lv[0]]),
        ("{} studies held out whole recordings, events or periods, and {} tested on another day, site, array or data set", [lv[1], lv[2]]),
        ("{} of the {} studies from 2026 used one of these stricter tests, against {} of {} in 2025", [f["strict_year"]["2026"], yr["2026"], f["strict_year"]["2025"], yr["2025"]]),
        ("{} of the {} comparisons with new data show a loss", [p[new]["worse"], p[new]["n"]]),
        ("the median is a loss in all {} studies", [same(one[new]["worse"], one[new]["studies"])]),
        ("The median loss is {} points and the range is wide", [med(new)]),
        ("Of the {} studies, {} report a latency, {} a parameter count and {} both", [f["included"], f["latency_reported"], f["params_reported"], f["both_reported"]]),
        ("yet only {} studies report them", [f["metrics"]["False or nuisance alarms"]]),
        ("{} of the {} hold out recordings, events or sites, against {} of the remaining {}", [f["geo_strict"], f["geo_n"], f["rest_strict"], f["included"] - f["geo_n"]]),
        ("None of the {} studies on tunnels and track beds has one, and only {} of the {} on wells and storage",
         [sum(g["n"] for g in untested) if not any(g["strict"] for g in untested) else -1, geo["Wells and storage"]["strict"], geo["Wells and storage"]["n"]]),
        ("The two largest encoders have {} and {} million parameters", [round(x) for x in encoders]),
        ("{} studies share two public sets", [f["two_sets"]]),
        ("{} studies link to their code", [f["code"]]),
        ("met by more than {} of the {} studies", [max(met), f["included"]]),
        ("which removed {} records before screening, and {} reports could not be retrieved", [f["closed"], f["not_retrieved"]]),
        ("the {} studies from MDPI reflect this", [f["publisher"]["MDPI"]]),
        ("band energy would lose its place on the keep list after {} recoded findings and spatial context after {}", [band["slack"], space["slack"]]),
        ("They supply {} of the {} findings and {} of the {} comparisons, among them all {} on the split protocol and {} of the {} with new data",
         [big["findings"], f["evidence_n"], big["pairs"], f["pairs_n"], p["Split protocol"]["n"], p[new]["n"] - big["n"][new], p[new]["n"]]),
        ("Without them {} verdicts change", [len(big["changed"])]),
        ("The median loss on new data shrinks from {} to {} points, and the median cost of feature selection from {} to {} points, now from {} comparisons",
         [med(new), med(new, big["median"]), med(sub), med(sub, big["median"]), big["n"][sub]]),
        ("From {} records, {} open-access studies in {} application areas were coded", [f["identified"], f["included"], areas]),
        ("together with {} findings on feature families and {} comparisons made inside single studies", [f["evidence_n"], f["pairs_n"]]),
        ("[{} of {} findings], [low], [four studies, and one of them disagrees]", [phase["against"], phase["n"]]),
        ("The workbook holds all {} fields", [f["fields"]]),
    ]


def statements(f):
    """Words that stand for a count, such as "almost half" or "in every comparison"."""
    p, one, yr, moved, s = f["pairs"], f["by_study"], f["years"], f["moved_bar"], f["score"]
    join = {k: "Keep" for k in ("Learned compact code", "Spectral descriptors", "Time-frequency images", "Entropy")}
    band, learned, code = "Band or mode choice", "Handcrafted vs learned", s["Learned compact code"]
    return [
        ("more than half of the sample appeared in the last two years", 2 * (yr["2025"] + yr["2026"]) > f["included"]),
        ("Two applications make up almost half of the work", .4 < (f["app"]["Pipelines and cables"] + f["app"]["Perimeter and human activity"]) / f["included"] < .5),
        ("four in ten of them on questions about the ground", .35 < f["geo_n"] / f["included"] < .45),
        ("nearly always improves it", .9 < p[band]["better"] / p[band]["n"] < 1),
        ("Nothing changes when it is set at 75 or 80%. At 65% or less, four families would join the keep list, all with two thirds of their findings in support: the learned compact code, spectral descriptors, time–frequency images and entropy",
         moved == {"60": join, "65": join, "75": {}, "80": {}} and all(s[k]["pct"] == 67 for k in join)),
        ("spectral descriptors would pass the bar for keeping, and the marks of location would be left with too few studies",
         f["influential"]["changed"] == {"Spectral descriptors": "Keep", "Location and acquisition identity": "Too few studies"}),
        ("The learned compact code joined the keep list", f["verdict_changes"].get("Learned compact code") == ["Conditional", "Keep"]),
        ("entropy and the marks of location were left with too few studies", {k for k, v in f["verdict_changes"].items() if v[1] == "Too few studies"} == {"Entropy", "Location and acquisition identity"}),
        ("while a single one would lift the learned compact code onto it", code["supports"] / code["n"] < .7 <= (code["supports"] + 1) / code["n"]),
        ("Band choice and learned features swap places at the top", p[band]["median"] > p[learned]["median"] and one[band]["median"] < one[learned]["median"]),
        ("On average, then, size buys very little", abs(f["sizes"]["all"]["median"]) < 1),
        ("speak against them and none in their favor", s["Sub-bands outside the source band"]["supports"] == 0),
        ("Three of four studies test their model on data drawn from the same recordings", .7 < 1 - f["heldout"] / f["included"] < .8),
    ]


# Places that the PRISMA checklist points to, by number and name. A new section or table moves the numbers.
SECTIONS = {"3.2.1": "Identification", "3.2.2": "Screening", "3.2.3": "Eligibility", "3.2.4": "Data extraction", "3.2.5": "Synthesis", "3.2.6": "Automation", "3.2": "Systematic literature review",
            "3.3": "Visualization and reproducibility", "6.7": "Trends across applications", "7.1": "The evidence scorecard", "7.3": "Test before keeping", "7.5": "What each design choice buys",
            "8.1": "Robustness", "8.4": "Interpretability", "8.5": "What the evidence means for geo-disciplines", "8.6": "A workflow for lightweight models", "8.8": "A benchmark for DAS in geo-disciplines",
            "8.9": "Limitations of this review", "1": "Introduction", "2": "Related literature", "4": "Research landscape", "8": "Discussion (RQ4)", "9": "Conclusion"}
TABLES = {"1": "reviews", "2": "sources", "3": "terms", "4": "criteria", "5": "quality", "10": "selectionapp", "12": "intervals", "13": "choices", "15": "findings", "16": "geo", "17": "lean", "20": "benchmark"}
FIGURES = {"2": "prisma", "8": "scorecard", "10": "comparisons"}


def checklist(raw):
    import csv
    order = re.findall(r'(?m)^#include "sections/([\w\-]+)\.typ"', (PAPER / "main.typ").read_text(encoding="utf-8"))
    body = "\n".join(raw[n] for n in order if n in raw and not n.startswith("10"))
    level, heads = [0, 0, 0], {}
    for marks, title in re.findall(r"(?m)^(={1,3}) (.+?)(?: <[\w:\-]+>)?$", body):
        k = len(marks) - 1
        level = [*level[:k], level[k] + 1, *[0] * (2 - k)]
        heads[".".join(str(x) for x in level if x)] = title
    table = {str(i): x for i, x in enumerate(re.findall(r'#tbl\("([\w\-]+)"', body), 1)}
    figure = {str(i): x for i, x in enumerate(re.findall(r'#fig\("([\w\-]+)"', body), 1)}
    bad = [f"{n} is {have.get(n)}" for want, have in ((SECTIONS, heads), (TABLES, table), (FIGURES, figure)) for n, x in want.items() if have.get(n) != x]
    with open(ROOT / "data" / "prisma_checklist.csv", encoding="utf-8-sig") as f:
        where = [r["Where"] for r in csv.DictReader(f)]
    for kind, known in (("Section", SECTIONS), ("Table", TABLES), ("Fig", FIGURES)):
        for w in where:
            for part in re.findall(rf"\b{kind}s?\.? ([\d., and to]+)", w):
                bad += [f"{kind} {n} is not checked" for n in re.findall(r"\d+(?:\.\d+)*", part) if n not in known]
    return ("the PRISMA checklist points to the right places", not bad, "; ".join(bad[:5]) or f"{len(where)} items, {len(heads)} sections, {len(table)} tables and {len(figure)} figures")


def text():
    import csv
    import year_letters
    f = json.loads((PAPER / "data" / "facts.json").read_text(encoding="utf-8"))
    studies = json.loads((PAPER / "data" / "studies.json").read_text(encoding="utf-8"))
    rows = {}
    for name in ("10_source_bands", "4_included"):
        with open(ROOT / "data" / f"{name}.csv", encoding="utf-8-sig") as file:
            rows[name] = list(csv.DictReader(file))

    def look(m):
        v = f
        for k in m.group(2).split("/"):
            v = v[k]
        if m.group(1) in "Nw" and isinstance(v, int) and v < 10:
            return WORDS[v]
        return f"{round(abs(v) + 1e-9, 1)}" if m.group(1) == "pts" else str(v)

    raw = {p.stem: re.sub(r"(?m)^\s*//[^\n]*", "", p.read_text(encoding="utf-8")) for p in sorted((PAPER / "sections").glob("*.typ"))}
    full = "\n".join(raw.values())
    plain = re.sub(r'#(n|N|w|pts)\("([^"]+)"\)', look, full)
    plain = re.sub(r"\s*@(?!fig|tab|sec|eq)[\w:\-]+", "", plain)
    nested = r"((?:[^\[\]]|\[[^\]]*\])*)"
    plain = re.sub(rf"#named\[{nested}\]\[{nested}\]", r"\1", plain)          # the edition with names
    flat = fold(re.sub(r"#ind\b", "", plain))
    any_number = r"(\d(?:[\d.,]*\d)?|" + "|".join([a + (b or "") for a in TENS for b in ["", *WORDS[1:10]]][::-1] + WORDS[::-1]) + ")"
    lost, wrong = [], []
    todo = claims(f, [float(r["High (Hz)"]) for r in rows["10_source_bands"]], rows["4_included"])
    for template, want in todo:
        rx = any_number.join(re.escape(fold(t)) for t in template.split("{}"))
        m = re.search(rx, flat)
        if not m:
            lost.append(template)
        elif [number(g) for g in m.groups()] != [float(w) for w in want]:
            wrong.append(f"{template} -> {m.groups()} instead of {want}")
    out = [("counted sentences hold the current values", not lost and not wrong, f"{len(todo)} sentences" if not lost and not wrong else "\n      ".join(["", *(f"not found: {x}" for x in lost), *wrong]))]
    said = statements(f)
    bad = [f"not found: {t}" for t, _ in said if fold(t) not in flat] + [f"no longer true: {t}" for t, ok in said if not ok]
    out.append(("sentences that put a count in words are still true", not bad, "; ".join(bad) or f"{len(said)} sentences"))

    out.append(checklist(raw))

    bib = (PAPER / "references.bib").read_text(encoding="utf-8")
    keys = re.findall(r"(?m)^@\w+\{([^,]+),", bib)
    cited = set(re.findall(r"@([a-z]+\d{4}[a-z]+)\b", full)) | set(re.findall(r'#by\("([^"]+)"\)', full))
    table = {s["key"] for s in studies}
    out.append(("every citation is in references.bib", cited <= set(keys) and table <= set(keys), ", ".join(sorted((cited | table) - set(keys))) or f"{len(cited | table)} works cited"))
    out.append(("every reference is cited", set(keys) <= cited | table, ", ".join(sorted(set(keys) - cited - table)) or f"{len(keys)} entries"))
    dois = [d.lower() for d in re.findall(r"(?mi)^\s*doi\s*=\s*\{([^}]+)\}", bib)]
    twice = {d for d in dois if dois.count(d) > 1} | {k for k in keys if keys.count(k) > 1}
    out.append(("no reference is listed twice", not twice, ", ".join(twice) or f"{len(dois)} with DOI"))
    new, letters = year_letters.apply(bib)
    out.append(("works by the same authors in the same year carry letters", new == bib, f"{len(letters)} letters" if new == bib else "run scripts/year_letters.py"))
    out.append(("all included studies are in the appendix table", len(table) == f["included"], f"{len(table)} in the table, {len(cited & table)} also discussed"))

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    want = [f"{f['sizes']['networks']} networks", f"{f['identified']} records", f"{f['included']} open-access studies", f"{f['geo_n']} of them", f"{f['evidence_n']} findings", f"{f['pairs_n']} comparisons", f"{len(f['scorecard'])} feature families"]
    gone = [w for w in want if w not in readme]
    out.append(("the README shows the current counts", not gone, "; ".join(f"no '{w}'" for w in gone) or f"{len(want)} counts"))

    for kind, call in (("fig", "fig"), ("tab", "tbl|#study-table")):
        names = re.findall(rf'#(?:{call.replace("#", "")})\("([\w\-]+)"', full)
        first = [m.start() if (m := re.search(rf"@{kind}:{x}(?![\w-])", full)) else -1 for x in names]
        out.append((f"every {'figure' if kind == 'fig' else 'table'} is mentioned in the text", names and min(first) >= 0, ", ".join(x for x, i in zip(names, first) if i < 0) or f"{len(names)}"))
        if kind == "fig":
            files = {p.stem for p in (PAPER / "figures").glob("*.pdf")}
            out.append(("every figure file is used", set(names) == files, ", ".join(set(names) ^ files) or f"{len(files)} files"))
            stale = [x for x in names if older(PAPER / "figures" / f"{x}.pdf", ROOT / "scripts" / "make_figures.py")]
            out.append(("figures are newer than the script that draws them", not stale, ", ".join(stale) or "all"))
    return out


def older(file, *sources):
    """A minute of tolerance, because a download of the project gives all files about the same time."""
    return not file.exists() or file.stat().st_mtime + 60 < max(p.stat().st_mtime for p in sources)


# -------------------------------------------------------------------- build

def tinymist():
    home = Path.home()
    found = [p for d in (".vscode", ".vscode-insiders", ".cursor", ".vscode-oss") for p in (home / d / "extensions").glob("myriad-dreamin.tinymist-*/out/tinymist*")]
    return sorted(p for p in found if p.suffix in ("", ".exe"))[-1:]


def build():
    exe = tinymist()
    if not exe:
        return [("paper compiles", False, "Tinymist was not found; install the VS Code extension 'Tinymist Typst'")]
    with tempfile.TemporaryDirectory() as d:
        def export(target, *options):
            return subprocess.run([str(exe[0]), "compile", "--root", str(ROOT), "--font-path", str(PAPER / "fonts"), *options, str(PAPER / "main.typ"), str(Path(d) / target)],
                                  capture_output=True, text=True, encoding="utf-8", errors="replace")
        with ThreadPoolExecutor(3) as pool:
            jobs = [pool.submit(export, "p.pdf"), pool.submit(export, "p-{0p}.png", "--ppi", "72"), pool.submit(export, "blind.pdf", "--input", "anonymous=true")]
            pdf, png, blind = (j.result() for j in jobs)
        size = (Path(d) / "p.pdf").stat().st_size if (Path(d) / "p.pdf").exists() else 0
        pages = sorted(Path(d).glob("p-*.png"))
        spill = [str(i) for i, f in enumerate(pages, 1) if spills(f)]
    out = []
    for what, run in (("the paper compiles without warnings", pdf), ("so does the edition without names", blind)):
        log = run.stdout + run.stderr
        n = len(re.findall(r"(?mi)^\s*(?:warning|error)\b", log))
        out.append((what, run.returncode == 0 and size and not n, log.strip()[:600] if n or run.returncode else f"{size / 1e6:.1f} MB"))
    parts = [*PAPER.glob("*.typ"), *(PAPER / "sections").glob("*.typ"), *(PAPER / "data").glob("*.json"), *(PAPER / "figures").glob("*.pdf"), PAPER / "references.bib"]
    return out + [("nothing leaves the text area, every figure and table has room", png.returncode == 0 and pages and not spill, f"pages {', '.join(spill)}" if spill else f"{len(pages)} pages"),
                  ("DAS-SLR-Paper.pdf is the current text", not older(ROOT / "DAS-SLR-Paper.pdf", *parts), "newer than all of its parts" if not older(ROOT / "DAS-SLR-Paper.pdf", *parts) else "run .\\build.ps1")]


def spills(file):
    """True when something is printed in the side margins or between the text area and the page number (1 pixel = 1 pt).
    The template prints a red bar in the margin beside a figure or table that has no room in its column."""
    import numpy as np
    from PIL import Image
    ink = np.asarray(Image.open(file).convert("L")) < 140
    return bool(ink[745:755].any() or ink[40:745, :33].any() or ink[40:745, 563:].any())


# --------------------------------------------------------------- submission

def inside(pdf):
    """All bytes of a PDF with the compressed parts unpacked, in lower case: metadata, links and file names."""
    b = pdf.read_bytes(); out = [b]
    for m in re.finditer(rb"(?<!end)stream\r?\n", b):
        try:
            out.append(zlib.decompressobj().decompress(b[m.end():b.find(b"endstream", m.end())]))
        except zlib.error:
            pass                                           # not compressed, so already searched as it is
    return b"\n".join(out).decode("latin-1").lower()


def submission():
    import export_submission as x
    with ThreadPoolExecutor(2) as pool:                    # both editions are read from Typst at the same time
        list(pool.map(x.read_paper, (False, True)))
    tex, names, d, _ = x.manuscript()
    want = {"manuscript-anonymized.tex": tex, "title-page.tex": x.title_page(), "highlights.txt": x.highlights()}
    old = [n for n, t in want.items() if not (x.OUT / n).exists() or (x.OUT / n).read_text(encoding="utf-8") != t]
    figures = {f"Figure_{i}.pdf": PAPER / "figures" / n for i, n in enumerate(names, 1)}
    stale = [n for n, p in figures.items() if not (x.OUT / n).exists() or (x.OUT / n).read_bytes() != p.read_bytes()]
    pdfs = [n for n in want if n.endswith(".tex") and older(x.OUT / n.replace(".tex", ".pdf"), x.OUT / n)]
    there = [n for n in x.SUPPLEMENTS if (x.OUT / n).exists()]          # they are copies and not part of the repository
    packed = [n for n in there if x.outdated(n)]
    abstract = re.sub(r"\\,|[{}$]", "", re.sub(r"\\[a-zA-Z]+\{([^{}]*)\}", r"\1", d["abstract"])).replace("~", " ").split()
    out = [("the submission files equal the paper", not old, ", ".join(old) + "; run .\\build.ps1 -Submission" if old else f"{tex.count('cite')} citations, {tex.count('begin{table')} tables in parts, {len(names)} figures"),
           ("the submission figures are the current ones", not stale, ", ".join(stale) or f"{len(names)} files"),
           ("the PDF files belong to the text", not pdfs, ", ".join(pdfs) or "compiled after the last export"),
           ("the supplementary files hold the current workbook, data and scripts", not packed, ", ".join(packed) or (f"{len(there)} files" if there else "not written yet; .\\build.ps1 -Submission writes them")),
           ("the abstract has at most 250 words and no citation", 100 < len(abstract) <= 250 and "cite" not in d["abstract"], f"{len(abstract)} words"),
           ("there are one to seven keywords", 1 <= len(d["keywords"]) <= 7, f"{len(d['keywords'])}")]
    # the authors may appear as authors of a cited work, but nowhere else
    first = [p["name"].rsplit(" ", 1)[0].split(" ")[0] for p in x.read_paper(True)[0]["authors"]] + ["Safuwan"]
    words = [w for w in first if w != "Mohd"] + [x.read_paper(True)[0]["email"], "utp.edu", "PETRONAS", "TotalEnergies", "Islam Indonesia", "reeyan-afzal-khan", "our own study", "authors of this review"]
    head = tex[:tex.index("\\begin{thebibliography}")]
    found = [f"manuscript: {w}" for w in words if w.lower() in head.lower()]
    hints = ["reeyan-afzal-khan", "journal-slr-fefs-das", "authors of this review", "authors' own", "our own", "utp.edu.my", str(Path.home().name) + "\\", "Users/" + Path.home().name]
    for name, parts in x.SUPPLEMENTS.items():
        for part, blob in parts():
            t = blob.decode("utf-8", errors="ignore").lower()
            found += [f"{name}/{part}: {w}" for w in hints if w.lower() in t]
    for p in [x.OUT / "manuscript-anonymized.pdf"] + sorted(x.OUT.glob("Figure_*.pdf")):
        t = inside(p)
        found += [f"{p.name}: {w}" for w in hints + first[:1] + ["petronas"] if w.lower() in t]
    return out + [("nothing in them names the authors", not found, "; ".join(found[:5]) or f"{len(words) + len(hints)} words searched")]


# ----------------------------------------------------------------- features

def features():
    import lean_features as lean
    with ThreadPoolExecutor(2) as pool:
        fixed, loose = (j.result()[3] for j in (pool.submit(lean.check), pool.submit(lean.check, fixed=False)))
    s = (PAPER / "sections" / "08-discussion.typ").read_text(encoding="utf-8")
    worst = max(fixed, key=fixed.get)
    return [("no feature moves by more than 2% of its spread", "moved no value by more than 2% of its spread" in s and fixed[worst] <= .02, f"largest change {fixed[worst]:.1%}, {worst}"),
            ("an open reference band moves the band share by more than half", "moved by more than half of its spread" in s and loose["band_share"] > .5, f"{loose['band_share']:.0%}")]


def run(name):
    t = time.time()
    try:
        return name, globals()[name](), time.time() - t
    except Exception as e:                     # a crash is a failed check, not a silent pass
        return name, [(f"{name} could not run", False, f"{type(e).__name__}: {e}")], time.time() - t


if __name__ == "__main__":
    start, failed, total = time.time(), 0, 0
    parts = ["data", "formulas", "boards", "text", "build", "submission", "features"]
    with ProcessPoolExecutor(len(parts)) as pool:
        for name, results, spent in pool.map(run, parts):
            print(f"\n{name} ({spent:.1f} s)")
            for what, ok, note in results:
                total += 1
                failed += not ok
                print(f"  {'ok  ' if ok else 'FAIL'}  {what}: {note}")
    print(f"\n{total - failed} of {total} checks passed in {time.time() - start:.0f} s")
    sys.exit(1 if failed else 0)
