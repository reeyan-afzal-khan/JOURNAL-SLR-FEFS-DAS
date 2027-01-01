"""Write the files that Geodata and AI asks for at submission.

    python -X utf8 scripts/export_submission.py             write submission/ and compile it
    python -X utf8 scripts/export_submission.py --tex-only  write submission/ without compiling
    python -X utf8 scripts/export_submission.py --check     only say whether submission/ matches the paper
    python -X utf8 scripts/export_submission.py --named     also write the manuscript with names, for
                                                            the publisher once the paper is accepted

The journal reviews without names, so the manuscript and the title page are separate files. It
takes LaTeX as source, with every figure in a file of its own. Text, tables, numbers and
references are read from the Typst files (through paper/latex.typ), so edit paper/sections/*.typ
and run this script again. Changes made in submission/ are overwritten.
"""
import argparse
import functools
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "submission"
BOOK = ROOT / "DAS-SLR-Workbook.xlsx"
STUDY_HEIGHT = 520  # points of Table B.1 per page; lower it if the log says a float is too large

PREAMBLE = r"""% Written by scripts/export_submission.py from the Typst files in paper/. Do not edit by hand.
% Compile with pdfLaTeX, three times. The reference list is part of this file, so BibTeX is not needed.
\documentclass[preprint,5p,twocolumn,times,authoryear<<options>>]{elsarticle}
\usepackage[T1]{fontenc}
\usepackage{amsmath,textcomp,array,booktabs,tabularx,xcolor}
\usepackage[colorlinks=true,allcolors=link]{hyperref}
% For line numbers: \usepackage[switch]{lineno}\AtBeginDocument{\linenumbers}
\definecolor{link}{RGB}{11,111,164}
\hypersetup{pdftitle={<<title>>},pdfkeywords={<<pdfkeywords>>}}
\AtBeginDocument{\hypersetup{allcolors=link}\urlstyle{same}}
\expandafter\def\expandafter\UrlBreaks\expandafter{\UrlBreaks\do\0\do\1\do\2\do\3\do\4\do\5\do\6\do\7\do\8\do\9}
\journal{<<journal>>}

% captions: "Table 1" on a line of its own above the title, "Fig. 1." in front of the text
\renewcommand{\figurename}{Fig.}
\makeatletter
\def\captionoftable{table}
\long\def\@makecaption#1#2{\footnotesize\raggedright
  \ifx\@captype\captionoftable\textbf{#1}\par #2\par\vskip4pt
  \else\vskip6pt\textbf{#1.} #2\par\fi}
\newcommand{\resettables}{\@addtoreset{table}{section}\setcounter{table}{0}}
\setlength{\@fptop}{0pt}\setlength{\@dblfptop}{0pt}
\makeatother

% tables: small type, horizontal rules only
\newcommand{\tablefont}{\fontsize{7.4}{8.6}\selectfont\hyphenpenalty=10000\exhyphenpenalty=10000 }
\newcommand{\studyfont}{\fontsize{6.4}{7.1}\selectfont\hyphenpenalty=10000 \setlength{\tabcolsep}{2.4pt}}
\newcommand{\notefont}{\fontsize{7}{8.2}\selectfont\raggedright }
\setlength{\tabcolsep}{3.2pt}
\setlength{\aboverulesep}{1.5pt}\setlength{\belowrulesep}{1.5pt}
\renewcommand{\tabularxcolumn}[1]{p{#1}}

% room for floats, small type for the references
\setcounter{topnumber}{4}\setcounter{dbltopnumber}{3}\setcounter{totalnumber}{6}
\renewcommand{\topfraction}{.95}\renewcommand{\dbltopfraction}{.95}\renewcommand{\textfraction}{.05}
\renewcommand{\floatpagefraction}{.85}\renewcommand{\dblfloatpagefraction}{.92}
\emergencystretch=1.5em
\clubpenalty=1000\widowpenalty=3000
\def\bibfont{\footnotesize}
\setlength{\bibsep}{1.5pt plus .5pt}

\begin{document}
\begin{frontmatter}
\title{<<title>>}
<<people>>\begin{abstract}
<<abstract>>
\end{abstract}
\begin{keyword}
<<keywords>>
\end{keyword}
\end{frontmatter}
"""

TITLE_PAGE = r"""% Written by scripts/export_submission.py from the Typst files in paper/.
% Title page for the double anonymized review. It is uploaded apart from the manuscript.
\documentclass[preprint,10pt,authoryear]{elsarticle}
\usepackage[T1]{fontenc}
\usepackage{textcomp}
\usepackage{lmodern}
\usepackage[a4paper,margin=22mm]{geometry}
\usepackage[hidelinks]{hyperref}
\hypersetup{pdftitle={Title page: <<title>>}}
\journal{<<journal>>}
\begin{document}
\begin{frontmatter}
\title{<<title>>}
<<people>>\end{frontmatter}

\section*{ORCID}
<<orcid>>

\section*{Acknowledgments}
<<funding>>

\section*{Declaration of competing interest}
<<interest>>

\section*{CRediT authorship contribution statement}
\textit{To be completed by the authors before submission. Name the roles of each author from this list: Conceptualization, Data curation, Formal analysis, Funding acquisition, Investigation, Methodology, Project administration, Resources, Software, Supervision, Validation, Visualization, Writing -- original draft, Writing -- review \& editing.}

\noindent <<roles>>

\section*{Data availability}
<<data>>

\end{document}
"""


# ---------------------------------------------------------------- the paper, read through Typst
def compiler():
    found = sorted(Path.home().glob(".vscode/extensions/myriad-dreamin.tinymist-*/out/tinymist.exe"))
    exe = shutil.which("typst") or shutil.which("tinymist") or (str(found[-1]) if found else None)
    if not exe:
        sys.exit("Typst was not found. Install the VS Code extension Tinymist.")
    return exe


@functools.lru_cache(maxsize=2)
def read_paper(named):
    """The paper as LaTeX text, the cited works (key -> place in the list, names, year) and the list itself."""
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "paper.html"
        options = [] if named else ["--input", "anonymous=true"]
        r = subprocess.run([compiler(), "compile", "--root", str(ROOT), "--font-path", str(ROOT / "paper/fonts"), "--format", "html",
                            "--input", "edition=latex", "--input", f"study-height={STUDY_HEIGHT}", *options, str(ROOT / "paper/latex.typ"), str(page)],
                           capture_output=True, text=True, encoding="utf-8")
        if r.returncode or not page.exists():
            sys.exit("Typst could not read the paper:\n" + r.stdout + r.stderr)
        s = page.read_text(encoding="utf-8")
    d = json.loads(html.unescape(re.search(r'<pre id="paper">(.*?)</pre>', s, re.S).group(1)))
    works = {}
    for key, loc, text in re.findall(r'<p id="cite-([^"]+)">\(<a href="#([^"]+)"[^>]*>(.*?)</a>\)', s):
        names, year = html.unescape(text).rsplit(", ", 1)
        works[key] = (loc, names, year)
    items = dict(re.findall(r'<li id="([^"]*)">(.*?)</li>', s, re.S))
    if {w[0] for w in works.values()} != set(items):
        sys.exit(f"{len(works)} works are cited but the reference list has {len(items)}")
    return d, works, items


SIGNS = {"\\": r"\textbackslash{}", "%": r"\%", "&": r"\&", "#": r"\#", "$": r"\$", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
         "\u00a0": "~", "–": "--", "—": "---", "−": "$-$", "φ": r"$\varphi$", "Φ": r"$\Phi$", "ϕ": r"$\phi$", "“": "``", "”": "''", "‘": "`", "’": "'",
         "×": r"$\times$", "µ": r"\textmu{}", "²": "$^2$", "…": r"\ldots{}"}


def esc(s):
    return "".join(SIGNS.get(c, c) for c in s)


def reference(item):
    """One entry of the reference list, from HTML to LaTeX."""
    item = re.sub(r"</?span[^>]*>", "", item)
    out = []
    for tag, body in re.findall(r"(<[^>]*>)|([^<]+)", item):
        if body:
            text = html.unescape(body)
            inside = out and out[-1].endswith("\\nolinkurl{")
            out.append(text if inside else esc(re.sub(r"\s+", " ", text)))
        elif tag == "<em>":
            out.append(r"\emph{")
        elif tag == "</em>":
            out.append("}")
        elif tag.startswith("<a "):
            url = html.unescape(re.search(r'href="([^"]*)"', tag).group(1))
            out.append(r"\href{%s}{\nolinkurl{" % url.replace("%", r"\%").replace("#", r"\#"))
        elif tag == "</a>":
            out.append("}}")
        else:
            sys.exit("no LaTeX rule for this part of a reference: " + tag)
    return "".join(out).strip()


def tidy(s, works):
    def joined(m):
        keys = sorted(re.findall(r"\\citep\{([^}]*)\}", m.group(0)), key=lambda k: (works[k][1].casefold(), works[k][2]))
        return "\\citep{" + ", ".join(keys) + "}"
    s = re.sub(r"[ \t]*\n[ \t]*", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    s = re.sub(r"\\citep\{[^}]*\}(?:\s*\\citep\{[^}]*\})+", joined, s)
    s = re.sub(r"(?<=[\w.,)}%$]) (?=\\citep\{)", "~", s).replace(",~\\citep", ", \\citep")
    s = s.replace("et al. ", "et al.\\ ").replace("vs. ", "vs.\\ ")
    return s.strip()


def figures(s):
    """Figures are numbered in the order of the text: figures/pipeline.pdf becomes Figure_1.pdf."""
    names = []

    def number(m):
        names.append(m.group(1))
        return "{Figure_%d.pdf}" % len(names)
    return re.sub(r"\{figures/([^}]+)\}", number, s), names


def people(d, contact=True):
    out = []
    for i, p in enumerate(d["authors"]):
        mark = "\\corref{cor1}" if i == 0 else ""
        out.append("\\author[%s]{%s%s}" % (p["aff"], p["name"], mark) + ("\n\\ead{%s}" % d["email"].replace("_", r"\_") if i == 0 else ""))
    out.append("\\cortext[cor1]{Corresponding author}")
    out += ["\\address[%d]{%s}" % (i, a) for i, a in enumerate(d["affiliations"], 1)]
    return "\n".join(out) + "\n"


def manuscript(named=False):
    d, works, items = read_paper(named)
    body, names = figures(tidy(d["body"], works))
    body = body.replace("%APPENDIX%", "\\appendix\\resettables\n", 1).replace("%APPENDIX%", "")
    if body.count("%BIBLIOGRAPHY%") != 1:
        sys.exit("the reference list has no place in the text")
    order = sorted(works, key=lambda k: int(works[k][0].split("-")[-1]))
    refs = "\\begin{thebibliography}{%d}\n" % len(order)
    for k in order:
        loc, who, year = works[k]
        refs += "\\bibitem[{%s(%s)%s}]{%s} %s\n" % (esc(who), year, esc(who.replace(" & ", " and ")), k, reference(items[loc]))
    fill = {"title": d["title"], "journal": d["journal"], "options": "" if named else ",doubleblind", "people": people(d) if named else "",
            "keywords": " \\sep ".join(d["keywords"]), "pdfkeywords": ", ".join(d["keywords"]), "abstract": tidy(d["abstract"], works)}
    head = re.sub(r"<<(\w+)>>", lambda m: fill[m.group(1)], PREAMBLE)
    tex = head + "\n" + body.replace("%BIBLIOGRAPHY%", refs + "\\end{thebibliography}") + "\n\n\\end{document}\n"
    return tex, names, d, works


def section(body, title):
    """The text of an unnumbered section."""
    m = re.search(r"\\section\*\{" + re.escape(title) + r"\}[^\n]*\n(.*?)(?=\n\\section|\n\\appendix|\Z)", body, re.S)
    if not m:
        sys.exit(f"the paper has no section called {title}")
    return m.group(1).strip()


def title_page():
    d, works, _ = read_paper(named=True)
    plain = lambda s: re.sub(r"\\citep\{([^}]*)\}", lambda m: "(%s, %s)" % (esc(works[m.group(1)][1]), works[m.group(1)][2]), s)
    # cross-references would point into the other file
    plain2 = lambda s: re.sub(r"\s*(?:in|and) Section~\\ref\{[^}]*\}(?= \()", "", plain(s)).replace("Section~\\ref{sec:limits}", "the section on limitations")
    fill = {"title": d["title"], "journal": d["journal"], "people": people(d),
            "orcid": "\\\\\n".join("%s: \\href{https://orcid.org/%s}{%s}" % (p["name"], p["orcid"], p["orcid"]) for p in d["authors"]),
            "funding": plain2(section(d["body"], "Acknowledgments").split("%BIBLIOGRAPHY%")[0].strip()),
            "interest": plain2(section(d["body"], "Declaration of competing interest")),
            "roles": "\\\\\n".join("%s: \\dotfill" % p["name"] for p in d["authors"]),
            "data": re.sub(r"~?\s*\(Khan et al\., \d{4}\)", "", plain2(section(d["body"], "Data availability")))}
    return re.sub(r"<<(\w+)>>", lambda m: fill[m.group(1)], TITLE_PAGE)


# ---------------------------------------------------------------- highlights
def highlights():
    """Three to five lines of at most 85 characters, for the field in the submission system."""
    f = json.loads((ROOT / "paper/data/facts.json").read_text(encoding="utf-8"))
    strict = f["heldout"]
    lines = [
        f"{f['evidence_n']} findings sort {len(f['scorecard'])} DAS feature families into keep, conditional and discard.",
        "Keep energy in the source band and spatial context across neighboring channels.",
        "Sub-bands outside the source band and spectral phase can be discarded first.",
        "A network with 1,391 parameters matched a Transformer 20,000 times its size.",
        f"Only {strict} of {f['included']} studies test on recordings, days or sites that were held out."]
    long = [s for s in lines if len(s) > 85]
    if long:
        sys.exit("highlights must not be longer than 85 characters: " + " | ".join(long))
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- supplementary files without names
NOTE = """Supplementary File 2: scripts, coded data and notebook

scripts/      build_workbook.py   builds the Excel workbook from the CSV files in data/
              review.py           counts everything that the paper reports
              make_figures.py     draws the figures into paper/figures
              lean_features.py    the twelve starting features, with a test on simulated signals
              search.py           the queries of the second search round
data/         every stage of the review as CSV, with the codebook and the PRISMA checklist
notebooks/    interactive versions of the charts

To run the scripts, install the packages in requirements.txt and place Supplementary File 1
in this folder under the name DAS-SLR-Workbook.xlsx. Then, for example:

    python -X utf8 scripts/review.py
    python -X utf8 scripts/make_figures.py
    python -X utf8 scripts/lean_features.py
"""
SCRIPTS = ("build_workbook.py", "recalc.ps1", "review.py", "year_letters.py", "figstyle.py", "make_figures.py", "lean_features.py", "search.py", "export_csv.py")


# remarks in the data that tell a reader which included study is by the authors
HINTS = {"Written by the authors of this review; scored with that conflict in mind": "Scored by the same rules as the other studies",
         "One author of this review is among the authors; scored with that conflict in mind. ": ""}


def anonymous(text):
    for hint, neutral in HINTS.items():
        text = text.replace(hint, neutral)
    text = re.sub(r"(?ms)^@misc\{khan2027dataset,.*?^\}\n*", "", text)
    return re.sub(r"https?://github\.com/reeyan-afzal-khan/[\w./-]*", "(link removed for the review)", text)


def supplement_1():
    """The workbook part by part, without that remark and without the last editor and the folder path that Excel stores."""
    with zipfile.ZipFile(BOOK) as book:
        for part in book.namelist():
            blob = book.read(part)
            if part == "docProps/core.xml":
                blob = re.sub(rb"<cp:lastModifiedBy>.*?</cp:lastModifiedBy>", b"<cp:lastModifiedBy>Review team</cp:lastModifiedBy>", blob)
            elif part == "xl/workbook.xml":
                blob = re.sub(rb"(?s)<mc:AlternateContent(?:(?!</mc:AlternateContent>).)*?absPath.*?</mc:AlternateContent>", b"", blob)
            elif part == "xl/sharedStrings.xml" or part.startswith("xl/worksheets/sheet"):
                blob = anonymous(blob.decode("utf-8")).encode("utf-8")
            yield part, blob


def supplement_2():
    yield "README.txt", NOTE.encode("utf-8")
    files = [ROOT / "requirements.txt", ROOT / "paper/references.bib"] + [ROOT / "scripts" / n for n in SCRIPTS] + sorted((ROOT / "data").glob("*.csv")) + sorted((ROOT / "notebooks").glob("*.ipynb")) + sorted((ROOT / "paper/data").glob("*.json"))
    for p in files:
        yield p.relative_to(ROOT).as_posix(), anonymous(p.read_bytes().decode("utf-8")).encode("utf-8")


SUPPLEMENTS = {"Supplementary_File_1.xlsx": supplement_1, "Supplementary_File_2.zip": supplement_2}


def outdated(name):
    """True when a supplementary file is missing or no longer holds what the project holds."""
    if not (OUT / name).exists():
        return True
    with zipfile.ZipFile(OUT / name) as z:
        return {n: z.read(n) for n in z.namelist()} != dict(SUPPLEMENTS[name]())


# ---------------------------------------------------------------- compiling
def compile_pdf(name):
    """Run pdfLaTeX until the references are settled; return pages and what the log complains about."""
    exe = shutil.which("pdflatex")
    if not exe:
        print(f"submission/{name}.tex written. pdflatex was not found, so compile the folder on Overleaf or install MiKTeX.")
        return 0, []
    with tempfile.TemporaryDirectory() as tmp:
        for run in range(5):
            r = subprocess.run([exe, "-interaction=nonstopmode", "-halt-on-error", "-output-directory", tmp, f"{name}.tex"],
                               cwd=OUT, capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
            log = (Path(tmp) / f"{name}.log").read_text(encoding="utf-8", errors="replace")
            if r.returncode:
                sys.exit(f"pdfLaTeX stopped at {name}.tex:\n" + "\n".join(log[log.find("\n!"):].splitlines()[:14]))
            if run and not re.search(r"Rerun to get|There were undefined (?:references|citations)|Label\(s\) may have changed", log):
                break
        try:
            shutil.copy2(Path(tmp) / f"{name}.pdf", OUT / f"{name}.pdf")
        except PermissionError:
            sys.exit(f"submission/{name}.pdf is open in another program. Close it and run this again.")
    log = re.sub(r"(?<=[^\n]{79})\n", "", log)  # TeX breaks its lines at 79 characters
    notes = re.findall(r"(?:Reference|Citation) `[^']*' [^.]*undefined|Missing character: [^\n]*|Float too large for page by [\d.]+pt|Label `[^']*' multiply defined", log)
    notes += [f"text sticks out by {w} pt near line {n}" for w, n in re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\) in \w+ at lines (\d+)", log) if float(w) > 4]
    pages = re.search(r"Output written on .*?\((\d+) pages?", log, re.S)
    return int(pages.group(1)) if pages else 0, list(dict.fromkeys(notes))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tex-only", action="store_true", help="do not run pdfLaTeX")
    ap.add_argument("--check", action="store_true", help="compare submission/ with the paper and change nothing")
    ap.add_argument("--named", action="store_true", help="also write the manuscript with the names of the authors")
    a = ap.parse_args()
    tex, names, _, _ = manuscript()
    texts = {"manuscript-anonymized.tex": tex, "title-page.tex": title_page(), "highlights.txt": highlights()}
    if a.named:
        texts["manuscript-named.tex"] = manuscript(named=True)[0]
    if a.check:
        old = [n for n, t in texts.items() if not (OUT / n).exists() or (OUT / n).read_text(encoding="utf-8") != t] + [n for n in SUPPLEMENTS if outdated(n)]
        print("submission/ is older than the paper (" + ", ".join(old) + "); run scripts/export_submission.py" if old else "submission/ matches the paper")
        sys.exit(1 if old else 0)
    OUT.mkdir(exist_ok=True)
    for n, t in texts.items():
        (OUT / n).write_text(t, encoding="utf-8", newline="\n")
    for i, n in enumerate(names, 1):
        shutil.copy2(ROOT / "paper/figures" / n, OUT / f"Figure_{i}.pdf")
    for n, parts in SUPPLEMENTS.items():
        with zipfile.ZipFile(OUT / n, "w", zipfile.ZIP_DEFLATED) as z:
            for name, blob in parts():
                z.writestr(name, blob)
    print(f"submission/ written: {', '.join(texts)}, {len(names)} figures and 2 supplementary files")
    if a.tex_only:
        return
    for n in texts:
        if n.endswith(".tex"):
            pages, notes = compile_pdf(n[:-4])
            if pages:
                print(f"  {n[:-4]}.pdf, {pages} page{'s' if pages > 1 else ''}")
            for t in notes:
                print("    " + t)


if __name__ == "__main__":
    main()
