"""Build the review workbook from the tables in data/.

    python scripts/build_workbook.py            build once
    python scripts/build_workbook.py --force    rebuild and replace an existing workbook

After the first build the workbook is the master copy of the review. Edit it in
Excel; the figures and the paper read it through scripts/review.py. A rebuild
throws those edits away, so it needs --force.
"""
import csv
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.chart.text import RichText
from openpyxl.drawing.line import LineProperties
from openpyxl.drawing.text import CharacterProperties, Font as DFont, Paragraph, ParagraphProperties
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.formula import ArrayFormula

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "DAS-SLR-Workbook.xlsx"

BLUE, ORANGE, TEAL, YELLOW, PLUM = "1B6CA8", "E07B39", "1A9988", "DFA21C", "9B3F7D"
RED, INK, GREY, HEAD, PANEL, INPUT = "B8404A", "1C2733", "5B6770", "00609C", "F3F7FA", "FFF7CC"
thin = Side(style="thin", color="D9E0E6")
BOX = Border(bottom=thin)


def table(name):
    with open(DATA / f"{name}.csv", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]


def number(v):
    """Turn numeric text into numbers so that Excel can count and sort them."""
    try:
        x = float(v)
    except ValueError:
        return v
    return int(x) if x.is_integer() and "e" not in v.lower() else x


def head(ws, row, labels, col=1):
    for i, t in enumerate(labels):
        c = ws.cell(row, col + i, t)
        c.font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=HEAD)
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = 32


def put(ws, ref, value, fmt=None, bold=False, color=INK, size=10, fill=None, wrap=False, border=True):
    c = ws[ref]
    c.value = ArrayFormula(ref, value[1:-1]) if isinstance(value, str) and value.startswith("{=") else value
    c.font = Font(name="Arial", size=size, bold=bold, color=color)
    c.alignment = Alignment(wrap_text=wrap, vertical="top" if wrap else "center")
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = PatternFill("solid", fgColor=fill)
    if border:
        c.border = BOX
    return c


# ------------------------------------------------------------------ stage sheets
def stage(wb, title, name, widths, derived=(), inputs=(), numeric=(), height=30, links=(), tab=HEAD, freeze="C2"):
    """Write one data table. `derived` holds (header, formula with {r}, number format)."""
    ws = wb.create_sheet(title)
    ws.sheet_properties.tabColor = tab
    cols, rows = table(name)
    drop = {h for h, *_ in derived} & set(cols)
    cols_all = []
    for h in cols:
        cols_all.append(h)
    for h, _, _, after in derived:
        if h in drop:
            continue
        cols_all.insert(cols_all.index(after) + 1, h)
    cols_all += [h for h, _ in inputs if h not in cols_all]      # present in the CSV once a second reviewer has worked
    head(ws, 1, cols_all)
    pos = {h: L(i + 1) for i, h in enumerate(cols_all)}
    form = {h: (f, fmt) for h, f, fmt, _ in derived}
    body, bodyc = Font(name="Arial", size=9, color=INK), Font(name="Arial", size=9, color=HEAD, underline="single")
    al = Alignment(wrap_text=True, vertical="top")
    for n, r in enumerate(rows, 2):
        rec = dict(zip(cols, r))
        for i, h in enumerate(cols_all, 1):
            c = ws.cell(n, i)
            if h in form:
                f, fmt = form[h]
                c.value = f.format(r=n, **{k.replace(" ", "_"): v for k, v in pos.items()})
                c.number_format = fmt
            elif h in rec:
                v = rec[h]
                c.value = number(v) if h in numeric and v != "" else (v or None)
                if isinstance(c.value, int) and c.value >= 1000 and h != "Year":
                    c.number_format = "#,##0"
                if isinstance(c.value, str) and c.value[:1] in "=+-@" and len(c.value) > 1:
                    c.value, c.data_type = v, "s"
            c.font, c.alignment, c.border = body, al, BOX
            if h in links and rec.get(h):
                c.hyperlink = rec[h] if rec[h].startswith("http") else "https://doi.org/" + rec[h]
                c.font = bodyc
        ws.row_dimensions[n].height = height
    last = len(rows) + 1
    for h, choices in inputs:
        col = pos[h]
        for n in range(2, last + 1):
            ws[f"{col}{n}"].fill = PatternFill("solid", fgColor=INPUT)
        if choices:
            dv = DataValidation(type="list", formula1='"' + ",".join(choices) + '"', allow_blank=True)
            dv.error, dv.showErrorMessage = "Choose " + " or ".join(choices), True
            ws.add_data_validation(dv)
            dv.add(f"{col}2:{col}{last}")
    for i, h in enumerate(cols_all, 1):
        ws.column_dimensions[L(i)].width = widths.get(h, 16)
    ws.freeze_panes = freeze
    ws.auto_filter.ref = f"A1:{L(len(cols_all))}{last}"
    ws.sheet_view.zoomScale = 90
    ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "landscape", 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "1:1"
    return ws, pos, last


# ------------------------------------------------------------------ dashboards
def txt(size=900, bold=False, color=GREY):
    cp = CharacterProperties(sz=size, b=bold, solidFill=color, latin=DFont(typeface="Arial"))
    return RichText(p=[Paragraph(pPr=ParagraphProperties(defRPr=cp), endParaRPr=cp)])


def chart(ws, anchor, title, cats, series, colors, kind="bar", stacked=False, w=17, h=8.5, labels=True, fmt="0"):
    c = BarChart()
    c.type, c.grouping = kind, "stacked" if stacked else "clustered"
    c.overlap = 100 if stacked else 0
    c.gapWidth = 45
    for s in series:
        c.add_data(s, titles_from_data=True)
    c.set_categories(cats)
    for s, col in zip(c.series, colors):
        s.graphicalProperties = GraphicalProperties(solidFill=col)
        s.graphicalProperties.line = LineProperties(solidFill="FFFFFF", w=9525)
        if labels:
            s.dLbls = DataLabelList()
            s.dLbls.showVal, s.dLbls.showSerName, s.dLbls.showCatName = True, False, False
            s.dLbls.showLegendKey, s.dLbls.showPercent = False, False
            s.dLbls.numFmt = '0;;' if fmt == "0" else fmt
            s.dLbls.txPr = txt(800, color="FFFFFF" if stacked else INK)
    c.title = title
    c.title.tx.rich.p[0].pPr = ParagraphProperties(
        defRPr=CharacterProperties(sz=1100, b=True, solidFill=INK, latin=DFont(typeface="Arial")))
    for run in c.title.tx.rich.p[0].r:
        run.rPr = CharacterProperties(sz=1100, b=True, solidFill=INK, latin=DFont(typeface="Arial"))
    c.title.overlay = False
    c.roundedCorners = False
    c.x_axis.delete = c.y_axis.delete = False
    c.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill="E6EAEE", w=6350))
    c.y_axis.number_format = "0"
    for ax in (c.x_axis, c.y_axis):
        ax.txPr = txt()
        ax.graphicalProperties = GraphicalProperties(ln=LineProperties(solidFill="C9D2DA", w=6350))
        ax.majorTickMark = "none"
    if kind == "bar":
        c.x_axis.scaling.orientation = "maxMin"
    if len(colors) > 1:
        c.legend.position, c.legend.overlay, c.legend.txPr = "b", False, txt()
    else:
        c.legend = None
    c.graphical_properties = GraphicalProperties(ln=LineProperties(solidFill="D9E0E6", w=9525))
    c.width, c.height = w, h
    ws.add_chart(c, anchor)


class Dash:
    """A dashboard sheet: title, one-line reading guide and stacked tables."""

    def __init__(self, wb, name, title, note, widths=(34, 12, 12, 12, 12, 12, 12)):
        self.ws = wb.create_sheet(name)
        self.ws.sheet_properties.tabColor = TEAL
        self.ws.sheet_view.showGridLines = False
        put(self.ws, "A1", title, size=14, bold=True, color=HEAD, border=False)
        put(self.ws, "A2", note, color=GREY, border=False)
        self.ws.row_dimensions[1].height = 24
        for i, w in enumerate(widths, 1):
            self.ws.column_dimensions[L(i)].width = w
        self.r = 4

    def table(self, header, rows, total=True, share_of=None, fmts=None, caption=None):
        """rows: list of lists; strings starting with = are formulas. {r} is the row."""
        ws = self.ws
        if caption:
            put(ws, f"A{self.r}", caption, bold=True, border=False)
            self.r += 1
        top = self.r
        head(ws, top, header)
        first = top + 1
        last = top + len(rows)
        text = {i for i, v in enumerate(rows[0], 1) if i == 1 or (isinstance(v, str) and not v.startswith(("=", "{="))) or (fmts or {}).get(i) == "General"}
        for i in range(2, len(header) + 1):
            ws.cell(top, i).alignment = Alignment(wrap_text=True, vertical="center", horizontal="left" if i in text else "right", indent=1 if i in text else 0)
        for n, row in enumerate(rows, first):
            for i, v in enumerate(row, 1):
                if isinstance(v, str):
                    v = v.replace("{r}", str(n)).replace("{first}", str(first)).replace("{last}", str(last))
                fmt = (fmts or {}).get(i)
                c = put(ws, f"{L(i)}{n}", v, fmt=fmt or ("0" if i > 1 else None))
                if i in text:
                    c.alignment = Alignment(vertical="center", horizontal="left", indent=1 if i > 1 else 0)
        if total:
            t = last + 1
            put(ws, f"A{t}", "Total", bold=True, fill=PANEL)
            for i in range(2, len(header) + 1):
                fmt = (fmts or {}).get(i) or "0"
                put(ws, f"{L(i)}{t}", f"=SUM({L(i)}{first}:{L(i)}{last})", bold=True, fill=PANEL, fmt=fmt)
            last_row = t
        else:
            last_row = last
        self.r = last_row + 3
        return first, last


def unlink_labels(path):
    """Stop chart labels from inheriting the cell format, so that zeros stay hidden."""
    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(path) as a, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as b:
        for item in a.infolist():
            x = a.read(item.filename)
            if item.filename.startswith("xl/charts/chart"):
                x = x.replace(b'formatCode="0;;" />', b'formatCode="0;;" sourceLinked="0" />').replace(b'formatCode="0;;"/>', b'formatCode="0;;" sourceLinked="0"/>')
            b.writestr(item, x)
    shutil.move(tmp, path)


def main():
    if OUT.exists() and "--force" not in sys.argv:
        sys.exit(f"{OUT.name} already exists. Add --force to rebuild it and lose any edits made in Excel.")
    wb = Workbook()
    readme = wb.active
    readme.title = "Readme"
    dash_order = []

    # ---- stage sheets first, so that the dashboards know their columns
    w1 = {"No.": 6, "Database": 15, "Search Date": 12, "Query": 18, "Title": 62, "Authors": 34, "Year": 8, "Venue": 32, "DOI": 28,
          "Record ID": 10, "Duplicate": 11, "Open Access": 11, "Outcome": 18}
    ws1, p1, n1 = stage(wb, "1 Identification", "1_identification", w1, numeric=("No.", "Year"), links=("DOI",), height=26, freeze="C2",
                        derived=[("Outcome", '=IF({Duplicate}{r}="Yes","Duplicate",IF({Open_Access}{r}="No","Not open access","Screened"))', "General", "Open Access")])
    w2 = {"Record ID": 10, "Title": 60, "Authors": 30, "Year": 8, "Venue": 28, "DOI": 27, "Databases": 20, "Document Type": 14, "Matched Topics": 34,
          "Rating 1st Round": 10, "Rating 2nd Round": 10, "Final Rating": 9, "Exclusion Code": 11, "Note": 34, "Decision": 11, "Reviewer 2 Decision": 14, "Agreement": 11}
    ws2, p2, n2 = stage(wb, "2 Screening", "2_screening", w2, numeric=("Year", "Rating 1st Round", "Rating 2nd Round"), links=("DOI",), height=26,
                        derived=[("Final Rating", "={Rating_1st_Round}{r}+{Rating_2nd_Round}{r}", "0.0", "Rating 2nd Round"),
                                 ("Decision", '=IF(AND({Final_Rating}{r}>=1.5,{Exclusion_Code}{r}=""),"Include","Exclude")', "General", "Note")],
                        inputs=[("Reviewer 2 Decision", ("Include", "Exclude")), ("Agreement", None)])
    for n in range(2, n2 + 1):
        c = ws2[f"{p2['Agreement']}{n}"]
        c.value = f'=IF({p2["Reviewer 2 Decision"]}{n}="","",IF({p2["Reviewer 2 Decision"]}{n}={p2["Decision"]}{n},1,0))'
        c.fill = PatternFill()
    w3 = {"Record ID": 10, "Study ID": 9, "Title": 60, "Year": 8, "Venue": 28, "DOI": 27, "Route": 14, "Full Text": 13, "Retrieval Note": 34, "QA Objectives": 11,
          "QA Methodology": 13, "QA Limitations": 12, "QA Findings": 10, "QA Total": 9, "Exclusion Code": 11, "Note": 34, "Decision": 13, "Reviewer 2 Decision": 14}
    ws3, p3, n3 = stage(wb, "3 Eligibility", "3_eligibility", w3, numeric=("Year", "QA Objectives", "QA Methodology", "QA Limitations", "QA Findings"), links=("DOI",), height=26, freeze="D2",
                        derived=[("QA Total", '=IF(COUNT({QA_Objectives}{r}:{QA_Findings}{r})=0,"",SUM({QA_Objectives}{r}:{QA_Findings}{r}))', "0.0", "QA Findings"),
                                 ("Decision", '=IF({Full_Text}{r}="Not retrieved","Not retrieved",IF({Exclusion_Code}{r}<>"","Exclude",IF({QA_Total}{r}>=2.5,"Include","Exclude")))', "General", "Note")],
                        inputs=[("Reviewer 2 Decision", ("Include", "Exclude"))])
    w4 = {h: 26 for h in table("4_included")[0]}
    w4.update({"No.": 6, "Study ID": 9, "Paper Title": 48, "DOI / URL": 30, "Year": 8, "Country": 15, "Application Domain": 20, "Feature Type": 13, "ML / DL Category": 14,
               "Best Reported Result": 40, "Feature Role / Ablation Insight": 48, "Key Contribution": 48, "Limitations / Remarks": 40, "Future Direction": 40, "Specific Features Used": 40,
               "Record ID": 10, "Risk of Bias": 11, "Parameters (M)": 12, "Latency (ms)": 11, "Accuracy (%)": 11, "Code Shared": 10, "Citations (OpenAlex)": 12, "Geo-Discipline": 26})
    ws4, p4, n4 = stage(wb, "4 Included", "4_included", w4, numeric=("No.", "Year", "Features Before", "Features After", "Parameters (M)", "Latency (ms)", "Accuracy (%)", "Citations (OpenAlex)"), links=("DOI / URL",), height=52, freeze="D2")
    w5 = {"No.": 6, "Study ID": 9, "Citation Key": 26, "Feature Family": 34, "Verdict": 11, "Evidence Type": 16, "Finding": 90, "Application Domain": 26}
    ws5, p5, n5 = stage(wb, "5 Feature Evidence", "5_feature_evidence", w5, numeric=("No.",), height=26,
                        derived=[("Application Domain", "=IFERROR(INDEX('4 Included'!$" + p4["Application Domain"] + ":$" + p4["Application Domain"] + ",MATCH({Study_ID}{r},'4 Included'!$" + p4["Study ID"] + ":$" + p4["Study ID"] + ",0)),\"\")", "General", "Finding")])
    w6 = {"No.": 6, "Study ID": 9, "Citation Key": 24, "Comparison": 24, "Data or Model": 26, "From": 34, "To": 34, "Metric": 16, "Location in Paper": 18, "Direction": 11}
    good = '=IF({Change}{r}="","",IF({Change}{r}=0,"Same",IF(({Change}{r}>0)=({Better}{r}="Higher"),"Better","Worse")))'
    ws6, p6, n6 = stage(wb, "6 Comparisons", "6_comparisons", w6, numeric=("No.", "Value From", "Value To", "Size From", "Size To", "Cost From", "Cost To"), height=26,
                        derived=[("Change", '=IF(OR({Value_From}{r}="",{Value_To}{r}=""),"",ROUND({Value_To}{r}-{Value_From}{r},4))', "0.00", "Value To"),
                                 ("Direction", good, "General", "Change"),
                                 ("Gain", '=IF({Change}{r}="","",IF({Better}{r}="Higher",{Change}{r},-{Change}{r}))', "0.00", "Direction"),
                                 ("In Points", '=IF(OR(ISNUMBER(SEARCH("%",{Metric}{r})),ISNUMBER(SEARCH("points",{Metric}{r}))),"Yes","No")', "General", "Gain"),
                                 ("Size Ratio", '=IF(OR({Size_From}{r}="",{Size_From}{r}=0,{Size_To}{r}=""),"",{Size_To}{r}/{Size_From}{r})', "0.000", "Size Unit"),
                                 ("Cost Ratio", '=IF(OR({Cost_From}{r}="",{Cost_From}{r}=0,{Cost_To}{r}=""),"",{Cost_To}{r}/{Cost_From}{r})', "0.000", "Cost Unit")])
    stage(wb, "7 Sensitivity", "7_sensitivity", {"Record ID": 10, "Title": 60, "DOI": 28, "Year": 8, "Application Domain": 24, "Selection Method": 30, "Features Before": 10, "Features After": 10,
                                                 "Classifier": 24, "Reported Finding": 60, "Read From": 18}, numeric=("Year", "Features Before", "Features After"), links=("DOI",), height=40, tab=GREY)
    stage(wb, "8 Benchmarks", "8_benchmarks", {"Study ID": 9, "Citation Key": 26, "Data Set": 20, "Protocol": 16, "Model": 26, "Model Class": 16, "Parameters": 13, "Accuracy (%)": 11, "Published Accuracy (%)": 13, "Location in Paper": 34},
          numeric=("Parameters", "Accuracy (%)", "Published Accuracy (%)"), height=16)
    # one value per study and kind of comparison, so that a paper with many comparisons does not weigh more
    ws9 = wb.create_sheet("9 Study Effects")
    ws9.sheet_properties.tabColor = HEAD
    head(ws9, 1, ["Comparison", "Study ID", "Pairs", "Median Gain (points)"])
    H6_, rows6 = table("6_comparisons")
    k6, i6, m6 = (H6_.index(x) for x in ("Comparison", "Study ID", "Metric"))
    pairs9 = sorted({(r[k6], r[i6]) for r in rows6 if "%" in r[m6] or "points" in r[m6]})
    rng6 = lambda h: f"'6 Comparisons'!${p6[h]}$2:${p6[h]}${n6}"
    for r, (kind, study) in enumerate(pairs9, 2):
        put(ws9, f"A{r}", kind, size=9)
        put(ws9, f"B{r}", study, size=9)
        put(ws9, f"C{r}", f'=COUNTIFS({rng6("Comparison")},A{r},{rng6("Study ID")},B{r},{rng6("In Points")},"Yes")', fmt="0", size=9)
        put(ws9, f"D{r}", f'{{=MEDIAN(IF(({rng6("Comparison")}=A{r})*({rng6("Study ID")}=B{r})*({rng6("In Points")}="Yes"),{rng6("Gain")}))}}', fmt="0.00", size=9)
    n9 = len(pairs9) + 1
    for c, w in zip("ABCD", (34, 10, 8, 20)):
        ws9.column_dimensions[c].width = w
    ws9.freeze_panes = "C2"
    ws9.auto_filter.ref = f"A1:D{n9}"
    stage(wb, "10 Source Bands", "10_source_bands", {"Target": 38, "Study ID": 10, "Citation Key": 30, "Application Domain": 26, "Low (Hz)": 9, "High (Hz)": 9, "Basis": 11, "How the Study Arrived at It": 62}, numeric=("Low (Hz)", "High (Hz)"), height=16)
    stage(wb, "11 Model Sizes", "11_model_sizes", {"Study ID": 10, "Citation Key": 30, "Data Set": 32, "Network": 36, "Role": 11, "Size": 13, "Size Unit": 12, "Score": 9, "Metric": 20, "Location in Paper": 46}, numeric=("Size", "Score"), height=16)
    stage(wb, "Search Strings", "search_strings", {"Database": 20, "Search Date": 12, "Fields": 20, "Search String": 120, "Filters": 26, "Hits": 8, "Records Exported": 11}, numeric=("Hits", "Records Exported"), height=120, tab=GREY)
    stage(wb, "Codebook", "codebook", {"Field": 22, "Value": 40, "Definition": 90}, height=16, tab=GREY)
    stage(wb, "PRISMA Checklist", "prisma_checklist", {"Part": 17, "Item": 7, "Topic": 38, "Reported": 11, "Where": 48, "Note": 78}, numeric=("Item",), height=26, tab=GREY)
    ws = wb["PRISMA Checklist"]
    for c in ws["B"]:
        c.alignment = Alignment(horizontal="left", vertical=c.alignment.vertical, wrap_text=True)
    for word, tint in (("Partly", "FBF0D3"), ("No", "F3D9DB")):
        ws.conditional_formatting.add(f"D2:D{ws.max_row}", CellIsRule(operator="equal", formula=[f'"{word}"'], fill=PatternFill("solid", bgColor=tint, fgColor=tint)))

    col = lambda sheet, pos, h: f"'{sheet}'!${pos[h]}:${pos[h]}"
    I1 = lambda h: col("1 Identification", p1, h)
    I2 = lambda h: col("2 Screening", p2, h)
    I3 = lambda h: col("3 Eligibility", p3, h)
    I4 = lambda h: col("4 Included", p4, h)
    I5 = lambda h: col("5 Feature Evidence", p5, h)
    I6 = lambda h: col("6 Comparisons", p6, h)
    _, inc = table("4_included")
    H4 = table("4_included")[0]
    field = lambda h: [r[H4.index(h)] for r in inc]

    def ranked(h, least=1):
        v = field(h)
        items = sorted(set(v), key=lambda x: (-v.count(x), x))
        return [x for x in items if v.count(x) >= least]

    def token(rng, t, extra=""):
        """Count cells whose list holds the exact token t ("a, b" or "a; b")."""
        parts = [f'"{t}"', f'"{t}, *"', f'"*, {t}"', f'"*, {t}, *"', f'"{t}; *"', f'"*; {t}"', f'"*; {t}; *"']
        return "=" + "+".join(f"COUNTIFS({rng},{p}{extra})" for p in parts)

    share = "=IF(SUM(B${first}:B${last})=0,0,B{r}/SUM(B${first}:B${last}))"
    of99 = f"=B{{r}}/COUNT({I4('No.')})"

    def dash(*a, **k):
        d = Dash(wb, *a, **k)
        dash_order.append(a[0])
        return d

    # ---- PRISMA
    d = dash("# PRISMA", "Selection flow", "Every number is counted from the stage sheets and matches the PRISMA figure in the paper.", widths=(58, 12, 48))
    dbs = ["OpenAlex", "Scopus", "Web of Science", "Europe PMC", "IEEE Xplore"]
    db = [[f"Records from {x}", f'=COUNTIF({I1("Database")},"{x}")', "Search of April 10, 2026" if x in ("Scopus", "Web of Science", "IEEE Xplore") else "Update of December 27, 2026"] for x in dbs]
    rows = db + [
        ["Records identified", "=SUM(B5:B9)", "All databases"],
        ["Duplicates removed", f'=COUNTIF({I1("Duplicate")},"Yes")', "Same DOI, or same title after cleaning"],
        ["Unique records", "=B10-B11", ""],
        ["Removed before screening: not open access", f'=COUNTIF({I1("Outcome")},"Not open access")', "Only open-access papers were eligible"],
        ["Records screened on title and abstract", "=B12-B13", ""],
        ["Excluded at screening", f'=COUNTIF({I2("Decision")},"Exclude")', "Reasons are on # Ratings"],
        ["Reports sought from databases", "=B14-B15", ""],
        ["Reports sought from other methods", f'=COUNTIF({I3("Route")},"Other methods")', "Reference lists and hand search"],
        ["Reports not retrieved", f'=COUNTIF({I3("Full Text")},"Not retrieved")', "Reasons are on # E&QA"],
        ["Full texts assessed", "=B16+B17-B18", ""],
        ["Excluded after full-text reading", f'=COUNTIF({I3("Decision")},"Exclude")', "Reasons are on # E&QA"],
        ["Studies included", "=B19-B20", "Must equal the row count of 4 Included"],
        ["Check: rows on 4 Included", f'=COUNT({I4("No.")})', '=IF(B21=B22,"OK","Mismatch")'],
    ]
    d.table(["Step", "Records", "Note"], rows, total=False)
    for r in (10, 12, 14, 19, 21):
        for c in "ABC":
            d.ws[f"{c}{r}"].font = Font(name="Arial", size=10, bold=True, color=INK)
            d.ws[f"{c}{r}"].fill = PatternFill("solid", fgColor=PANEL)

    # ---- Databases
    d = dash("# Databases", "Records by database", "Outcome of every exported record. A record counts as a duplicate in the database that was read later.")
    a, b = d.table(["Database", "Records", "Duplicates", "Not open access", "Screened"],
                   [[x, f'=COUNTIF({I1("Database")},A{{r}})'] + [f'=COUNTIFS({I1("Database")},$A{{r}},{I1("Outcome")},"{o}")' for o in ("Duplicate", "Not open access", "Screened")] for x in dbs])
    chart(d.ws, "H4", "Records by outcome", Reference(d.ws, min_col=1, min_row=a, max_row=b), [Reference(d.ws, min_col=c, min_row=a - 1, max_row=b) for c in (3, 4, 5)], [YELLOW, PLUM, BLUE], stacked=True)

    # ---- Years
    d = dash("# Years", "Studies by year and learning approach", "Year of first online publication.")
    a, b = d.table(["Year", "Included", "Machine learning", "Deep learning", "Hybrid", "Screened"],
                   [[y, f'=COUNTIF({I4("Year")},A{{r}})'] + [f'=COUNTIFS({I4("Year")},$A{{r}},{I4("ML / DL Category")},"{c}")' for c in ("Machine learning", "Deep learning", "Hybrid")] + [f'=COUNTIF({I2("Year")},A{{r}})'] for y in range(2020, 2027)])
    chart(d.ws, "I4", "Included studies per year", Reference(d.ws, min_col=1, min_row=a, max_row=b), [Reference(d.ws, min_col=c, min_row=a - 1, max_row=b) for c in (3, 4, 5)], [ORANGE, BLUE, PLUM], kind="col", stacked=True)
    a, b = d.table(["Year", "Included", "Handcrafted", "Learned", "Hybrid"],
                   [[y, f'=COUNTIF({I4("Year")},A{{r}})'] + [f'=COUNTIFS({I4("Year")},$A{{r}},{I4("Feature Type")},"{c}")' for c in ("Handcrafted", "Learned", "Hybrid")] for y in range(2020, 2027)], caption="Feature type per year")
    chart(d.ws, "I22", "Feature type per year", Reference(d.ws, min_col=1, min_row=a, max_row=b), [Reference(d.ws, min_col=c, min_row=a - 1, max_row=b) for c in (3, 4, 5)], [ORANGE, BLUE, PLUM], kind="col", stacked=True)

    # ---- Ratings
    d = dash("# Ratings", "Screening ratings and reviewer agreement", "A record passes with a final rating of 1.5 or more and no exclusion code.")
    a, b = d.table(["Final rating", "Records", "Share", "Included"], [[x, f'=COUNTIF({I2("Final Rating")},A{{r}})', share, f'=COUNTIFS({I2("Final Rating")},A{{r}},{I2("Decision")},"Include")'] for x in (0, .5, 1, 1.5, 2)], fmts={1: "0.0", 3: "0.0%"})
    chart(d.ws, "H4", "Records by final rating", Reference(d.ws, min_col=1, min_row=a, max_row=b), [Reference(d.ws, min_col=2, min_row=a - 1, max_row=b)], [BLUE], kind="col")
    H2, scr = table("2_screening")
    code = {r[H2.index("Exclusion Code")]: r[H2.index("Note")] for r in scr if r[H2.index("Exclusion Code")]}
    d.table(["Exclusion code", "Records", "Share", "Meaning"], [[c, f'=COUNTIF({I2("Exclusion Code")},A{{r}})', share, code[c]] for c in sorted(code)] +
            [["Rating below 1.5 only", f'=COUNTIFS({I2("Decision")},"Exclude",{I2("Exclusion Code")},"")', share, "No other reason recorded"]], total=False, fmts={3: "0.0%"}, caption="Reasons for exclusion at screening")
    r0 = d.r
    R2, DC = I2("Reviewer 2 Decision"), I2("Decision")
    d.table(["Second reviewer", "Value"], [
        ["Records rated by reviewer 2", f'=COUNTIF({R2},"Include")+COUNTIF({R2},"Exclude")'],
        ["Agreed decisions", f"=SUM({I2('Agreement')})"],
        ["Observed agreement", f'=IF(B{r0+2}=0,"Pending",B{r0+3}/B{r0+2})'],
        ["Agreement expected by chance", f'=IF(B{r0+2}=0,"Pending",(COUNTIFS({DC},"Include",{R2},"?*")*COUNTIF({R2},"Include")+COUNTIFS({DC},"Exclude",{R2},"?*")*COUNTIF({R2},"Exclude"))/B{r0+2}^2)'],
        ["Cohen's kappa", f'=IF(B{r0+2}=0,"Pending",IF(B{r0+5}=1,1,(B{r0+4}-B{r0+5})/(1-B{r0+5})))'],
    ], total=False, fmts={2: "0.00"}, caption="Agreement (fills in once reviewer 2 has rated the yellow column on 2 Screening)")
    for n in (r0 + 2, r0 + 3):
        d.ws[f"B{n}"].number_format = "0"

    # ---- Domain
    d = dash("# Domain", "Studies by application", "Each study has one main application.")
    a, b = d.table(["Application", "Studies", "Share", "Handcrafted", "Learned", "Hybrid"],
                   [[x, f'=COUNTIF({I4("Application Domain")},A{{r}})', share] + [f'=COUNTIFS({I4("Application Domain")},$A{{r}},{I4("Feature Type")},"{t}")' for t in ("Handcrafted", "Learned", "Hybrid")] for x in ranked("Application Domain")], fmts={3: "0.0%"})
    chart(d.ws, "I4", "Studies by application and feature type", Reference(d.ws, min_col=1, min_row=a, max_row=b), [Reference(d.ws, min_col=c, min_row=a - 1, max_row=b) for c in (4, 5, 6)], [ORANGE, BLUE, PLUM], stacked=True, h=10)

    # ---- Geo-disciplines
    d = dash("# Geo", "Studies by geo-discipline", "What a study asks of the ground or of a structure in it. A study can count in two rows, so there is no total.", widths=(42, 11, 13, 11, 11, 11, 11, 11, 11))
    geo = sorted({t for v in field("Geo-Discipline") for t in v.split("; ")} - {"None"}, key=lambda t: (-sum(t in v.split("; ") for v in field("Geo-Discipline")), t)) + ["None"]
    a, b = d.table(["Geo-discipline", "Studies", "Handcrafted", "Learned", "Hybrid", "Level 1", "Level 2", "Level 3", "Public data"],
                   [[x, token(I4("Geo-Discipline"), x)] + [token(I4("Geo-Discipline"), x, f',{I4("Feature Type")},"{t}"') for t in ("Handcrafted", "Learned", "Hybrid")] +
                    [token(I4("Geo-Discipline"), x, f',{I4("Validation Level")},"Level {k}*"') for k in (1, 2, 3)] + [token(I4("Geo-Discipline"), x, f',{I4("Dataset Availability")},"Public"')] for x in geo], total=False)
    put(d.ws, f"A{b + 2}", "Studies with a question about the ground", bold=True, border=False)
    put(d.ws, f"B{b + 2}", f'=COUNT({I4("No.")})-COUNTIF({I4("Geo-Discipline")},"None")', fmt="0", bold=True, border=False)
    chart(d.ws, "K4", "Test level by geo-discipline", Reference(d.ws, min_col=1, min_row=a, max_row=b - 1), [Reference(d.ws, min_col=c, min_row=a - 1, max_row=b - 1) for c in (6, 7, 8)], [RED, YELLOW, TEAL], stacked=True, h=9)

    # ---- Country
    d = dash("# Country", "Studies by country", "First affiliation of the first author, and any affiliation of any author.")
    a, b = d.table(["Country", "First author", "Share", "Any author"], [[x, f'=COUNTIF({I4("Country")},A{{r}})', share, token(I4("All Countries"), x)] for x in ranked("Country")], fmts={3: "0.0%"}, total=False)
    chart(d.ws, "H4", "Studies by country of the first author", Reference(d.ws, min_col=1, min_row=a, max_row=b), [Reference(d.ws, min_col=2, min_row=a - 1, max_row=b)], [BLUE], h=11)

    # ---- Publisher and venue
    d = dash("# Publisher", "Publishers and venues", "Venues with one study are on 4 Included.", widths=(48, 12, 12, 12, 12, 12))
    a, b = d.table(["Publisher", "Studies", "Share"], [[x, f'=COUNTIF({I4("Publisher")},A{{r}})', share] for x in ranked("Publisher")], fmts={3: "0.0%"})
    chart(d.ws, "G4", "Studies by publisher", Reference(d.ws, min_col=1, min_row=a, max_row=b), [Reference(d.ws, min_col=2, min_row=a - 1, max_row=b)], [BLUE], h=10)
    a, b = d.table(["Venue", "Studies", "Share of all"], [[x, f'=COUNTIF({I4("Venue / Source")},A{{r}})', of99] for x in ranked("Venue / Source", 2)], total=False, fmts={3: "0.0%"}, caption="Venues with two or more studies")
    chart(d.ws, "G26", "Venues with two or more studies", Reference(d.ws, min_col=1, min_row=a, max_row=b), [Reference(d.ws, min_col=2, min_row=a - 1, max_row=b)], [TEAL])

    # ---- Reference type
    d = dash("# Reference Type", "Document types", "Papers in proceedings series count as conference papers.")
    a, b = d.table(["Type", "Studies", "Share"], [[x, f'=COUNTIF({I4("Reference Type")},A{{r}})', share] for x in ("Journal article", "Conference paper")], fmts={3: "0.0%"})
    chart(d.ws, "H4", "Studies by document type", Reference(d.ws, min_col=1, min_row=a, max_row=b), [Reference(d.ws, min_col=2, min_row=a - 1, max_row=b)], [BLUE], h=5)

    # ---- Eligibility and QA
    d = dash("# E&QA", "Full-text stage and quality scores", "Four criteria score 0, 0.5 or 1. A study needs 2.5 of 4.", widths=(72, 12, 12, 12, 12, 12))
    a, b = d.table(["Quality score of included studies", "Studies", "Share"], [[x, f'=COUNTIFS({I3("QA Total")},A{{r}},{I3("Decision")},"Include")', share] for x in (2.5, 3, 3.5, 4)], fmts={1: "0.0", 3: "0.0%"})
    chart(d.ws, "G4", "Quality score of included studies", Reference(d.ws, min_col=1, min_row=a, max_row=b), [Reference(d.ws, min_col=2, min_row=a - 1, max_row=b)], [BLUE], kind="col")
    a, b = d.table(["Criterion", "Mean score", "Full marks", "Half marks", "No marks"], [[x, f'=AVERAGEIFS({I3("QA " + x)},{I3("Decision")},"Include")'] + [f'=COUNTIFS({I3("QA " + x)},{v},{I3("Decision")},"Include")' for v in (1, .5, 0)] for x in ("Objectives", "Methodology", "Limitations", "Findings")], total=False, fmts={2: "0.00"}, caption="Scores by criterion (included studies)")
    H3, el = table("3_eligibility")
    why = [r[H3.index("Retrieval Note")] for r in el if r[H3.index("Retrieval Note")]]
    d.table(["Reason", "Reports", "Share"], [[x, f'=COUNTIF({I3("Retrieval Note")},A{{r}})', share] for x in sorted(set(why), key=lambda x: (-why.count(x), x))], fmts={3: "0.0%"}, caption="Reports not retrieved")
    out = [(r[H3.index("Exclusion Code")], r[H3.index("Note")]) for r in el if r[H3.index("Exclusion Code")]]
    d.table(["Reason", "Reports"], [[f"{c}: {t}", f'=COUNTIFS({I3("Exclusion Code")},"{c}",{I3("Note")},"{t}")'] for c, t in sorted(set(out))], caption="Excluded after full-text reading")

    # ---- Techniques
    d = dash("# Techniques", "Learning models and selection methods", "The main proposed model of each study. Selection methods can overlap.")
    a, b = d.table(["Model family", "Studies", "Share", "Machine learning", "Deep learning", "Hybrid"],
                   [[x, f'=COUNTIF({I4("Model Family")},A{{r}})', share] + [f'=COUNTIFS({I4("Model Family")},$A{{r}},{I4("ML / DL Category")},"{t}")' for t in ("Machine learning", "Deep learning", "Hybrid")] for x in ranked("Model Family")], fmts={3: "0.0%"})
    chart(d.ws, "I4", "Studies by model family", Reference(d.ws, min_col=1, min_row=a, max_row=b), [Reference(d.ws, min_col=c, min_row=a - 1, max_row=b) for c in (4, 5, 6)], [ORANGE, BLUE, PLUM], stacked=True, h=11, labels=False)
    sel = ["Filter", "Wrapper", "Embedded", "Projection", "Learned bottleneck", "Band, channel or mode choice", "Masking or token study", "Model compression", "None"]
    semi = lambda rng, t: "=" + "+".join(f'COUNTIF({rng},{p})' for p in (f'"{t}"', f'"{t}; *"', f'"*; {t}"', f'"*; {t}; *"'))
    a, b = d.table(["Selection or reduction", "Studies", "Share of all"], [[x, semi(I4("Selection Class"), x), of99] for x in sel], total=False, fmts={3: "0.0%"}, caption="Feature selection and reduction")
    chart(d.ws, "I28", "Studies by selection or reduction method", Reference(d.ws, min_col=1, min_row=a, max_row=b), [Reference(d.ws, min_col=2, min_row=a - 1, max_row=b)], [TEAL], h=9)

    # ---- Metrics
    d = dash("# Metrics", "Evaluation metrics", "Metrics reported for the main result. One study can report several.")
    mets = [x for x in dict.fromkeys(t for s in field("Metric Groups") for t in s.split("; "))]
    cnt = {x: sum(x in s.split("; ") for s in field("Metric Groups")) for x in mets}
    a, b = d.table(["Metric", "Studies", "Share of all"], [[x, semi(I4("Metric Groups"), x), of99] for x in sorted(mets, key=lambda x: -cnt[x])], total=False, fmts={3: "0.0%"})
    chart(d.ws, "H4", "Studies by reported metric", Reference(d.ws, min_col=1, min_row=a, max_row=b), [Reference(d.ws, min_col=2, min_row=a - 1, max_row=b)], [BLUE])

    # ---- Setup
    d = dash("# Setup", "Data, labels and validation", "How each study was tested, and whether others can repeat it.", widths=(46, 12, 12, 12, 12, 12))
    vls = ["Level 1: random or unspecified split", "Level 2: separate recordings, events or times", "Level 3: new day, site, array or data set"]
    a, b = d.table(["Validation level", "Studies", "Share", "Low risk", "Unclear risk", "High risk"], [[x, f'=COUNTIF({I4("Validation Level")},A{{r}})', share] + [f'=COUNTIFS({I4("Validation Level")},$A{{r}},{I4("Risk of Bias")},"{k}")' for k in ("Low", "Unclear", "High")] for x in vls], fmts={3: "0.0%"})
    chart(d.ws, "H4", "Validation level and risk of bias", Reference(d.ws, min_col=1, min_row=a, max_row=b), [Reference(d.ws, min_col=c, min_row=a - 1, max_row=b) for c in (4, 5, 6)], [TEAL, YELLOW, RED], stacked=True)
    a, b = d.table(["Data availability", "Studies", "Share"], [[x, f'=COUNTIF({I4("Dataset Availability")},A{{r}})', share] for x in ("Public", "On request", "Not available", "Not stated")], fmts={3: "0.0%"})
    chart(d.ws, "H22", "Data availability", Reference(d.ws, min_col=1, min_row=a, max_row=b), [Reference(d.ws, min_col=2, min_row=a - 1, max_row=b)], [BLUE], h=7)
    d.table(["Data source", "Studies", "Share of all"], [[x, semi(I4("DAS Dataset Type"), x), of99] for x in ("Field", "Laboratory", "Public data set", "Simulation")], total=False, fmts={3: "0.0%"})
    d.table(["Label type", "Studies", "Share"], [[x, f'=COUNTIF({I4("Label Type")},A{{r}})', share] for x in ("Supervised", "Semi- or self-supervised", "Unsupervised")], fmts={3: "0.0%"})

    # ---- Features
    d = dash("# Features", "Feature domains", "One study can use several domains, so the counts add up to more than the number of studies.", widths=(28,) + (12,) * 12)
    doms = ["Learned", "Time", "Spatiotemporal image", "Frequency", "Time-frequency", "Spatial", "Wavelet", "Cepstral", "Mode decomposition", "Entropy"]
    dom_token = lambda t, extra="": "=" + "+".join(f'COUNTIFS({I4("Feature Domain")},{p}{extra})' for p in (f'"{t}"', f'"{t}, *"', f'"*, {t}"', f'"*, {t}, *"'))
    a, b = d.table(["Feature domain", "Studies", "Share of all"], [[x, dom_token(x), of99] for x in doms], total=False, fmts={3: "0.0%"})
    chart(d.ws, "F4", "Studies by feature domain", Reference(d.ws, min_col=1, min_row=a, max_row=b), [Reference(d.ws, min_col=2, min_row=a - 1, max_row=b)], [BLUE], h=8)
    d.r = max(d.r, 23)
    apps = ranked("Application Domain")
    a, b = d.table(["Feature domain"] + apps, [[x] + [dom_token(x, f',{I4("Application Domain")},{L(i)}${d.r + 1}') for i in range(2, len(apps) + 2)] for x in doms], total=False, caption="Studies by feature domain and application")
    d.ws.conditional_formatting.add(f"B{a}:{L(len(apps)+1)}{b}", ColorScaleRule(start_type="num", start_value=0, start_color="FFFFFF", end_type="max", end_color="7FB3D5"))
    d.ws.row_dimensions[a - 1].height = 42

    # ---- Evidence scorecard
    d = dash("# Evidence", "What to keep and what to discard", "Direction of effect in the included studies. The rule in the yellow cells sets the verdict.", widths=(38, 13, 13, 13, 13, 13, 11, 11, 11, 18))
    ws = d.ws
    for r, (t, v, f) in enumerate((("Fewest studies for a verdict", 3, "0"), ("Keep: smallest share in favor", .7, "0%"), ("Discard first: smallest share against", .5, "0%")), 4):
        put(ws, f"A{r}", t)
        put(ws, f"B{r}", v, fmt=f, fill=INPUT)
    d.r = 8
    H5, ev = table("5_feature_evidence")
    fam = [r[H5.index("Feature Family")] for r in ev]
    pos_ = lambda x: sum(r[H5.index("Feature Family")] == x and r[H5.index("Verdict")] == "Supports" for r in ev) / fam.count(x)
    studies_ = lambda x: len({r[H5.index("Study ID")] for r in ev if r[H5.index("Feature Family")] == x})
    fams = sorted(set(fam), key=lambda x: (studies_(x) < 3, -pos_(x), -fam.count(x), x))
    fr, sr = f"'5 Feature Evidence'!${p5['Feature Family']}$2:${p5['Feature Family']}$400", f"'5 Feature Evidence'!${p5['Study ID']}$2:${p5['Study ID']}$400"
    a, b = d.table(["Feature family", "Supports", "Neutral", "Against", "Findings", "Studies", "Share for", "Lower 95%", "Upper 95%", "Verdict"],
                   [[x] + [f'=COUNTIFS({I5("Feature Family")},$A{{r}},{I5("Verdict")},"{v}")' for v in ("Supports", "Neutral", "Against")] +
                    ["=SUM(B{r}:D{r})", f'=SUMPRODUCT(({fr}=A{{r}})/COUNTIFS({fr},{fr}&"",{sr},{sr}&""))', '=IF(E{r}=0,0,B{r}/E{r})',
                     "=(B{r}/E{r}+1.96^2/(2*E{r})-1.96*SQRT((B{r}/E{r})*(1-B{r}/E{r})/E{r}+1.96^2/(4*E{r}^2)))/(1+1.96^2/E{r})",
                     "=(B{r}/E{r}+1.96^2/(2*E{r})+1.96*SQRT((B{r}/E{r})*(1-B{r}/E{r})/E{r}+1.96^2/(4*E{r}^2)))/(1+1.96^2/E{r})",
                     '=IF(F{r}<$B$4,"Too few studies",IF(G{r}>=$B$5,"Keep",IF(AND(D{r}/E{r}>=$B$6,D{r}>B{r}),"Discard first","Conditional")))'] for x in fams],
                   total=False, fmts={7: "0%", 8: "0%", 9: "0%", 10: "General"})
    for t, c in (("Keep", "D5EFEA"), ("Conditional", "FBEFD0"), ("Discard first", "F4D9DB")):
        ws.conditional_formatting.add(f"J{a}:J{b}", CellIsRule(operator="equal", formula=[f'"{t}"'], fill=PatternFill("solid", bgColor=c, fgColor=c)))
    put(ws, f"A{b+2}", "Lower and upper values are Wilson 95% limits of the share in favor. They show how thin the evidence is; they are not a test.", color=GREY, border=False)
    d.r = b + 5
    steps = (.6, .65, .7, .75, .8)
    put(ws, f"A{d.r - 1}", "Verdict when the bar for keeping is moved", bold=True, border=False)
    head(ws, d.r, ["Feature family"] + [f"{x:.0%}" for x in steps])
    for k, x in enumerate(steps):
        c = put(ws, f"{L(k + 2)}{d.r}", x, fmt="0%", bold=True, color="FFFFFF", fill=HEAD)
        c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    for n in range(a, b + 1):
        m = d.r + 1 + n - a
        put(ws, f"A{m}", f"=A{n}")
        for k in range(len(steps)):
            put(ws, f"{L(k + 2)}{m}", f'=IF($F{n}<$B$4,"Too few",IF($G{n}>={L(k + 2)}${d.r},"Keep",IF(AND($D{n}/$E{n}>=$B$6,$D{n}>$B{n}),"Discard","Conditional")))').alignment = Alignment(horizontal="left", vertical="center", indent=1)
    for t, c in (("Keep", "D5EFEA"), ("Conditional", "FBEFD0"), ("Discard", "F4D9DB")):
        ws.conditional_formatting.add(f"B{d.r + 1}:F{d.r + 1 + b - a}", CellIsRule(operator="equal", formula=[f'"{t}"'], fill=PatternFill("solid", bgColor=c, fgColor=c)))
    chart(ws, "L4", "Direction of effect by feature family", Reference(ws, min_col=1, min_row=a, max_row=b), [Reference(ws, min_col=c, min_row=a - 1, max_row=b) for c in (2, 3, 4)], [TEAL, YELLOW, RED], stacked=True, h=12, labels=False)

    # ---- Comparisons
    d = dash("# Comparisons", "Within-study comparisons", "Change from the first to the second option. For the split protocol, a better score means an inflated score. For representation, the order of the two options is arbitrary, so read only the size.")
    H6, pr = table("6_comparisons")
    kinds = [r[H6.index("Comparison")] for r in pr]
    a, b = d.table(["Comparison", "Pairs", "Better", "Same", "Worse", "Share better"], [[x, f'=COUNTIF({I6("Comparison")},A{{r}})'] + [f'=COUNTIFS({I6("Comparison")},$A{{r}},{I6("Direction")},"{v}")' for v in ("Better", "Same", "Worse")] + ["=IF(SUM(C{r}:E{r})=0,0,C{r}/SUM(C{r}:E{r}))"] for x in sorted(set(kinds), key=lambda x: (-kinds.count(x), x))], total=False, fmts={6: "0%"})
    chart(d.ws, "I4", "Outcome of within-study comparisons", Reference(d.ws, min_col=1, min_row=a, max_row=b), [Reference(d.ws, min_col=c, min_row=a - 1, max_row=b) for c in (3, 4, 5)], [TEAL, YELLOW, RED], stacked=True, h=10, labels=False)

    kinds9 = [k for k, _ in pairs9]
    A9, D9 = f"'9 Study Effects'!$A$2:$A${n9}", f"'9 Study Effects'!$D$2:$D${n9}"
    pick = "IF(" + A9 + "=A{r}," + D9 + ")"
    a, b = d.table(["Comparison", "Studies", "Median gain", "Better", "Same", "Worse", "Lower 95%", "Upper 95%"],
                   [[x, f"=COUNTIF({A9},A{{r}})", "{=MEDIAN(" + pick + ")}"] + [f'=COUNTIFS({A9},A{{r}},{D9},"{o}")' for o in (">0", "=0", "<0")] +
                    ['{=IF(CRITBINOM(B{r},0.5,0.025)<1,"-",SMALL(' + pick + ",CRITBINOM(B{r},0.5,0.025)))}", '{=IF(CRITBINOM(B{r},0.5,0.025)<1,"-",LARGE(' + pick + ",CRITBINOM(B{r},0.5,0.025)))}"]
                    for x in sorted(set(kinds9), key=lambda x: (-kinds9.count(x), x))], total=False, fmts={3: "0.0", 7: "0.0", 8: "0.0"}, caption="One value per study, in points (sheet 9 Study Effects)")
    put(d.ws, f"A{b + 2}", "Lower and upper values are ranks of the study values and need no assumption about their distribution. At least six studies are needed.", color=GREY, border=False)

    # ---- Readme
    ws = readme
    ws.sheet_properties.tabColor = INK
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 30, 110
    put(ws, "A1", "Feature extraction and selection in distributed acoustic sensing", size=16, bold=True, color=HEAD, border=False)
    put(ws, "A2", "Workbook of the systematic review. Searches: April 10, 2026 and December 27, 2026. Studies published 2020 to 2026.", color=GREY, border=False)
    ws.row_dimensions[1].height = 28
    r = 4
    for t, s in (("How it works", "The numbered sheets hold the records at each stage of the review. The sheets that start with # count them with live formulas."),
                 ("Change a code", "Edit a cell on a numbered sheet. The dashboards update at once. Run build.ps1 to redraw the figures and rebuild the paper."),
                 ("Yellow cells", "These are for a second reviewer. On 2 Screening and 3 Eligibility, pick Include or Exclude in the yellow column. Example: Include."),
                 ("Agreement", "Cohen's kappa on # Ratings shows Pending until the yellow column on 2 Screening is filled in."),
                 ("How records were coded", "Screening, extraction and coding were done with a large language model (Claude Opus 5.6, Anthropic) that worked from the abstracts and full texts under the rules on the Codebook sheet. No independent second reviewer has checked the codes yet."),
                 ("Quality threshold", "Four criteria score 0, 0.5 or 1. A study needs 2.5 of 4. The template repository uses 3.5; the lower limit keeps short conference papers, and risk of bias is coded apart."),
                 ("Template", "Sheet names and the staged layout follow the workbook at github.com/SafwanAlselwi/RNN-LSTM-SLR.")):
        put(ws, f"A{r}", t, bold=True, wrap=True)
        put(ws, f"B{r}", s, wrap=True)
        ws.row_dimensions[r].height = 30
        r += 1
    r += 1
    head(ws, r, ["Sheet", "Content"])
    about = {"# PRISMA": "Selection flow, step by step", "# Databases": "Records by database and outcome", "# Years": "Studies per year by learning approach and feature type", "# Ratings": "Screening ratings, exclusion reasons and reviewer agreement",
             "# Domain": "Applications", "# Geo": "Questions about the ground, by geo-discipline", "# Country": "Countries", "# Publisher": "Publishers and venues", "# Reference Type": "Journal articles and conference papers", "# E&QA": "Quality scores, reports not retrieved and full-text exclusions",
             "# Techniques": "Model families and selection methods", "# Metrics": "Evaluation metrics", "# Setup": "Validation level, risk of bias, data availability and labels", "# Features": "Feature domains and their use by application",
             "# Evidence": "Keep, conditional and discard verdicts by feature family", "# Comparisons": "Outcome of within-study comparisons, also with one value per study",
             "1 Identification": f"All {n1 - 1} exported records", "2 Screening": f"{n2 - 1} open-access records with ratings and decisions", "3 Eligibility": f"{n3 - 1} reports sought, with retrieval, quality scores and decisions", "4 Included": f"{n4 - 1} studies with {len(H4)} fields each: the paper, the data, the codes, the results and remarks",
             "5 Feature Evidence": "What each study reports for or against a feature family", "6 Comparisons": "Paired results taken from the same paper", "7 Sensitivity": "Closed-access papers on feature selection, read at abstract level only", "8 Benchmarks": "Accuracy and model size on the two public benchmarks", "9 Study Effects": "Median gain of each study for each kind of comparison", "10 Source Bands": "Frequency bands that carried the target. An empty low value means everything below the high value", "11 Model Sizes": "Every network whose size and score a study states, where it does so for at least two", "Search Strings": "Exact queries, dates and hits", "Codebook": "Meaning of every code", "PRISMA Checklist": "Where each item of PRISMA 2020 is reported"}
    order = ["Readme"] + dash_order + ["1 Identification", "2 Screening", "3 Eligibility", "4 Included", "5 Feature Evidence", "6 Comparisons", "7 Sensitivity", "8 Benchmarks", "9 Study Effects", "10 Source Bands", "11 Model Sizes", "Search Strings", "Codebook", "PRISMA Checklist"]
    for s in order[1:]:
        r += 1
        c = put(ws, f"A{r}", s, color=HEAD)
        c.hyperlink = f"#'{s}'!A1"
        c.font = Font(name="Arial", size=10, color=HEAD, underline="single")
        put(ws, f"B{r}", about[s])
    wb._sheets = [wb[s] for s in order]
    wb.active = 0
    for w in wb.worksheets:
        w.sheet_view.tabSelected = w.title == "Readme"
    wb.properties.title = "Feature extraction and selection in distributed acoustic sensing: review workbook"
    wb.properties.creator = "Review team"
    wb.save(OUT)
    unlink_labels(OUT)
    print(f"Wrote {OUT.name} with {len(order)} sheets")
    if "--no-recalc" not in sys.argv:
        subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ROOT / "scripts" / "recalc.ps1"), str(OUT)], check=True)


if __name__ == "__main__":
    main()
