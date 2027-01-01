# Feature extraction and selection in distributed acoustic sensing

Data, code and manuscript of a systematic literature review. Distributed acoustic sensing (DAS) turns an optical fiber into thousands of vibration sensors, and the models that read its data are growing from small classifiers into Transformers. This review asks which features such models need and which can be discarded.

> **A systematic review on feature extraction and selection in distributed acoustic sensing data: Enabling lightweight and efficient learning across applications**<br>
> Reeyan Afzal Khan, Shuhaida Mohamed Shuhidan, Mohd Safuwan Shahabudin, Irving Vitra Paputungan<br>
> Manuscript prepared for *Geodata and AI* (Elsevier), January 2027. It has not been peer reviewed.

From 878 records, 134 open-access studies from 2020 to 2026 were included, 56 of them on questions about the ground or structures in it. The verdicts rest on 149 findings about 17 feature families and on 212 comparisons in which a study changed one element at a time.

![Evidence scorecard: findings for and against each feature family](paper/figures/scorecard.png)

| Keep | Test before keeping | Discard first |
|---|---|---|
| Energy in the frequency band of the source | Compact learned codes, amplitude, spectral descriptors, entropy | Sub-bands outside the source band |
| Spatial context across channels | Time-frequency images, wavelets, mode decomposition | Phase of spectral coefficients |
| | Shape factors, MFCC, other image encodings | Marks of the location, such as channel numbers |

## What to open first

| File | What it is |
|---|---|
| [DAS-SLR-Paper.pdf](DAS-SLR-Paper.pdf) | The paper |
| [DAS-SLR-Workbook.xlsx](DAS-SLR-Workbook.xlsx) | Every stage of the review in 31 sheets, with live counts. Start with the sheet *Readme* |
| [scripts/lean_features.py](scripts/lean_features.py) | The twelve starting features as one function that needs only NumPy |
| [submission/](submission) | The files for the journal: anonymized manuscript in LaTeX, title page, highlights, figures |
| [notebooks/DAS-SLR-Charts.ipynb](notebooks/DAS-SLR-Charts.ipynb) | Interactive charts. Open it in VS Code or Jupyter, because GitHub does not display them |

## The twelve features

```python
from lean_features import lean_features          # scripts/lean_features.py

# window: samples in rows, channels in columns
values = lean_features(window, rate=1000, spacing=5.0, band=(5, 80))
```

The values are in decibels, hertz, seconds and meters or carry no unit, so they can be compared between interrogators. `python scripts/lean_features.py` shows them on simulated signals. Their accuracy on real events has not been benchmarked.

## How the review works

The structure follows the open workflow of Al-Selwi et al. ([RNN-LSTM-SLR](https://github.com/SafwanAlselwi/RNN-LSTM-SLR)): numbered sheets for the stages, sheets that start with `#` for the counts, and a notebook for the charts.

| Stage | Sheet | Records |
|---|---|---|
| Identification | 1 Identification | 878 from Web of Science, Scopus, IEEE Xplore, OpenAlex and Europe PMC |
| Screening | 2 Screening | 328 titles and abstracts, rated on two questions |
| Eligibility | 3 Eligibility | 168 reports sought, 146 read, four quality questions |
| Inclusion | 4 Included | 134 studies with 63 fields each |

Added to that workflow: coded findings for and against each feature family (5), comparisons made inside single studies (6, 9), two sensitivity checks (7, *# Evidence*), benchmarks (8), source bands (10), size and score of 180 networks (11), geo-disciplines (*# Geo*), the search strings, a codebook and the PRISMA 2020 checklist.

The workbook is the master copy. Figures, tables and the counts in the sentences of the paper are read from it, so a changed code reaches the paper without copying numbers by hand.

## Change something and rebuild

You need Windows with Excel, Python 3.12 or later (tested with 3.14) and VS Code with the extension *Tinymist Typst*, which brings its own Typst compiler.

```powershell
python -m pip install -r requirements.txt
```

```powershell
.\build.ps1 -All
```

| To change | Edit | Then run |
|---|---|---|
| The text | `paper/sections/*.typ` (VS Code shows a preview; saving writes the PDF) | `.\build.ps1` |
| A code or a number | the numbered sheets of the workbook; save and close it | `.\build.ps1 -All` |
| A reference | `paper/references.bib` | `python -X utf8 scripts/year_letters.py`, then `.\build.ps1` |
| A figure | `scripts/make_figures.py` | `.\build.ps1 -All` |
| The files for the journal | nothing in `submission/`, it is overwritten | `.\build.ps1 -Submission` |

`.\build.ps1 -All` takes about half a minute. At the end it checks about 70 points: the CSV files against the sheets, every formula, the counted sentences of the paper, citations, page layout, and that the anonymized files name nobody.

A red bar in the margin of a page means that a figure or table has no room in its column. Move its `#fig` or `#tbl` a few paragraphs up or down in the text, or print it across both columns with `wide: true`.

## Folders

```
data/         every stage of the review as CSV, the plain-text twin of the workbook
paper/        the paper in Typst: sections, template, references, figures, fonts
scripts/      workbook, counts, figures, export to LaTeX, checks
notebooks/    interactive charts
submission/   generated files for the journal
```

| Script | Purpose |
|---|---|
| `build_workbook.py` | builds the workbook from `data/` (only needed to start over) |
| `export_csv.py` | writes the sheets back to `data/` |
| `review.py` | counts everything that the paper reports |
| `make_figures.py`, `figstyle.py` | draw the 15 figures |
| `lean_features.py` | the twelve starting features and their test |
| `export_submission.py` | writes `submission/` from the Typst files |
| `search.py` | repeats the searches in OpenAlex and Europe PMC |
| `year_letters.py` | letters for works by the same authors in the same year |
| `verify.py` | the checks |

## Notes on the data

- Records carry bibliographic fields only. The raw exports of Web of Science, Scopus and IEEE Xplore are not included because of the terms of those databases.
- Screening and coding have not been repeated by a second person. The yellow columns on *2 Screening* and *3 Eligibility* are meant for that, and Cohen's kappa appears on *# Ratings* once they are filled in. Corrections are welcome as an issue.
- The use of AI tools is described in Section 3.2.6 of the paper and in the declaration before the references.

## Citation and license

[CITATION.cff](CITATION.cff) has the citation; GitHub shows it under "Cite this repository". The authors have not chosen a license yet, so the usual copyright applies to text, data and code. The typeface Charis SIL in `paper/fonts` is under the SIL Open Font License ([OFL.txt](paper/fonts/OFL.txt)).
