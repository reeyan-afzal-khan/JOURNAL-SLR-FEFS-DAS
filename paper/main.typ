#import "template.typ": *

#let info = (
  title: "A systematic review on feature extraction and selection in distributed acoustic sensing data: Enabling lightweight and efficient learning across applications",
  short: "Feature extraction and selection in distributed acoustic sensing",
  description: "Systematic review of feature extraction and feature selection for machine learning on distributed acoustic sensing data",
  journal: "Geodata and AI",
  date: "January 2027",
  running: "Manuscript for Geodata and AI, January 2027",
  authors: (
    (name: "Reeyan Afzal Khan", orcid: "0009-0009-2547-2067", aff: "1"),
    (name: "Shuhaida Mohamed Shuhidan", orcid: "0000-0002-6317-4724", aff: "1"),
    (name: "Mohd Safuwan Shahabudin", orcid: "0009-0008-8021-0070", aff: "1"),
    (name: "Irving Vitra Paputungan", orcid: "0000-0001-7034-9003", aff: "1,2"),
  ),
  affiliations: (
    "Department of Computing, Faculty of Science, Management and Computing, Universiti Teknologi PETRONAS, 32610 Seri Iskandar, Perak, Malaysia",
    "Department of Informatics, Universitas Islam Indonesia, Yogyakarta 55584, Indonesia",
  ),
  email: "reeyan_24007271@utp.edu.my",
  // The journal allows one to seven keywords.
  keywords: ("Distributed acoustic sensing", "Feature extraction", "Feature selection", "Dimensionality reduction", "Lightweight models", "Machine learning", "Systematic literature review"),
)

#show: elsevier.with(info: info, abstract: include "sections/00-abstract.typ")

#include "sections/01-introduction.typ"
#include "sections/02-related.typ"
#include "sections/03-method.typ"
#include "sections/04-landscape.typ"
#include "sections/05-extraction.typ"
#include "sections/06-selection.typ"
#include "sections/07-keep.typ"
#include "sections/08-discussion.typ"
#include "sections/09-conclusion.typ"

#include "sections/10-back.typ"
