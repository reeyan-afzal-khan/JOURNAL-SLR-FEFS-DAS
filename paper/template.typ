// Layout in the style of an Elsevier journal page, for a manuscript meant for Geodata and AI.
// No packages, so it also compiles offline. The typeface is in paper/fonts.

#let blue = rgb("#0b6fa4")
#let ink = rgb("#111111")
#let soft = rgb("#5b6770")
#let band = rgb("#f2f4f6")
#let sans = "Arial"
#let serif = "Charis SIL"

// scripts/export_submission.py reads the paper with edition=latex. Some functions below then hand
// over their content instead of laying it out. With anonymous=true every sign of the authors is left
// out, because the journal reviews without names.
#let to-latex = sys.inputs.at("edition", default: "") == "latex"
#let anonymous = sys.inputs.at("anonymous", default: "") == "true"
// #named[our own study][one included study]: the first text is printed with names, the second without
#let named(open, closed) = if anonymous { closed } else { open }

// ---------------------------------------------------------------- numbers
// Counts in the text come from data/facts.json, which scripts/review.py
// writes from the Excel workbook. Example: #n("included") prints how many studies were included.
#let facts = json("data/facts.json")
#let fact(path) = { let v = facts; for k in path.split("/") { v = v.at(k) }; v }

#let fmt(x) = {
  let s = if type(x) == float and x == calc.round(x) { str(int(x)) } else { str(x) }
  let neg = s.starts-with("-") or s.starts-with("−")
  s = s.trim("-", at: start).trim("−", at: start)
  let parts = s.split(".")
  let digits = parts.first().clusters()
  let out = ""
  for (i, d) in digits.enumerate() {
    if i > 0 and calc.rem(digits.len() - i, 3) == 0 and digits.len() > 3 { out += "," }
    out += d
  }
  if parts.len() > 1 { out += "." + parts.last() }
  if neg { "−" + out } else { out }
}
#let n(path) = fmt(fact(path))

// Numbers as words, for the start of a sentence: #N("selection/Filter") prints "Nine".
#let words(k) = {
  let ones = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen")
  let tens = ("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")
  if k < 20 { ones.at(k) } else { tens.at(calc.quo(k, 10)) + if calc.rem(k, 10) > 0 { "-" + ones.at(calc.rem(k, 10)) } }
}
#let N(path) = { let s = words(int(fact(path))); upper(s.first()) + s.slice(1) }
// small counts as words inside a sentence, larger ones as digits
#let w(path) = { let k = int(fact(path)); if k < 10 { words(k) } else { fmt(k) } }
// size of a median change with one decimal: 12.25 -> 12.3, 10 -> 10.0
#let one(x) = { let s = str(calc.round(calc.abs(float(x)), digits: 1)); if "." in s { s } else { s + ".0" } }
#let pts(path) = one(fact(path))
// the same with its sign: +7.6, −3.2, 0.0
#let signed(x) = { let r = calc.round(float(x), digits: 1); (if r > 0 { "+" } else if r < 0 { "−" } else { "" }) + one(r) }
// indent for a paragraph that follows a list or a figure
#let ind = h(10pt)

// ---------------------------------------------------------------- citations
// Names as part of the sentence: #by("shi2021recognition") prints "Shi et al. (2021)".
// A work in brackets is cited as usual: @shi2021recognition prints "(Shi et al., 2021)".
#let by(key) = cite(label(key), form: "prose")

// ---------------------------------------------------------------- figures and tables
#let caption-text(label, body, below: false) = {
  set par(justify: false, leading: 0.55em, first-line-indent: 0pt, spacing: 3pt)
  set text(size: 7.3pt, fill: black)
  [#strong(label)#if below { linebreak() } else { h(3pt) }#body]
}

// Typst crops an image to the height left in the column, and in the last column it prints a float without enough room
// over its neighbor. Here the image always keeps its full height, and a float without enough room gets a red bar in the
// page margin, which scripts/verify.py reports. The cure is to move the float in the text or to print it `wide`.
#let whole(body, caption) = if to-latex { body } else { layout(room => {
  let tall(x) = measure(x, width: room.width).height
  let h = tall(body)
  if h + tall(text(size: 7pt, caption)) > room.height { std.place(top + left, dx: 10pt - here().position().x, rect(width: 8pt, height: h, fill: red)) }
  block(width: 100%, height: h, body)
}) }

// #fig("prisma", wide: true, alt: "...")[Short title. What to see.]
#let fig(name, caption, wide: false, width: 100%, alt: none, place: auto) = [
  #figure(
    whole(image("figures/" + name + ".pdf", width: width, alt: alt), caption),
    kind: image,
    supplement: [Fig.],
    placement: place,
    scope: if wide { "parent" } else { "column" },
    caption: caption,
  )
  #label("fig:" + name)
]

// The publisher wants this note in the caption of every drawing that explains something
// (flow charts, schematics), but not under charts of data.
#let drawn = [The script that draws this figure was written with Claude Opus 5.6 (Anthropic).]

// Horizontal rules only, above and below the head and at the end.
#let rules(x, y) = (top: if y == 0 { 0.6pt + black } else if y == 1 { 0.4pt + black } else { none })

// #tbl("name", [Title], (1fr, 2fr), notes: [...], [Head], [Head], [cell], [cell], ...)
// Notes are printed below the table, as the journal asks.
#let tbl(name, caption, cols, wide: false, size: 7pt, align: left, notes: none, place: auto, inset: 2.3pt, ..cells) = {
  let k = cols.len()
  let all = cells.pos()
  let body = {
    set std.align(left)
    set text(size: size, hyphenate: false)
    set par(justify: false, leading: 0.46em, first-line-indent: 0pt, spacing: 2pt)
    table(
      columns: cols,
      align: if type(align) == array { (x, y) => align.at(x) + top } else { align + top },
      inset: (x, y) => (left: if x == 0 { 0pt } else { 3.2pt }, right: if x == k - 1 { 0pt } else { 3.2pt }, y: if y == 0 { 3.2pt } else { inset }),
      stroke: rules,
      table.header(..all.slice(0, k)),
      ..all.slice(k),
      table.hline(stroke: 0.6pt + black),
    )
    if notes != none {
      if to-latex { metadata((is: "notes", body: notes)) } else { block(above: 4pt, width: 100%, std.align(left, text(size: 6.6pt, notes))) }
    }
  }
  [
    #figure(whole(body, caption), kind: table, supplement: [Table], placement: place, scope: if wide { "parent" } else { "column" }, caption: caption)
    #label("tab:" + name)
  ]
}

// Long table of the included studies. Rows are measured and split into floats of about the
// same height, because a table across both columns cannot break. Text runs on below each part.
#let study-size = 6pt
#let study-cols = (17pt, 70pt, 1.1fr, 1.45fr, 20pt, 1.05fr, 0.95fr, 18pt, 18pt, 1.0fr)
#let study-heads = ("ID", "Study", "Task", "Features", "Type", "Selection or reduction", "Model", "Test", "Risk", "Best result")
#let study-cells(s, mark: by) = {
  let short = (Handcrafted: "H", Learned: "L", Hybrid: "Hy")
  // en dash in ranges, true minus in front of a number
  let tidy(t) = t.replace(regex("(\\d)-(\\d)"), m => m.captures.at(0) + "–" + m.captures.at(1)).replace(regex("(^|\\s)-(\\d)"), m => m.captures.at(0) + "−" + m.captures.at(1))
  (s.id, [#mark(s.key)], s.task, tidy(s.features), short.at(s.ftype), if s.sclass == "None" [–] else { s.selection }, s.model, s.level.at(6), s.rob.first(), tidy(s.best))
}
#let study-sheet(part, mark: by) = {
  set text(size: study-size, hyphenate: false)
  set par(justify: false, leading: 0.42em, first-line-indent: 0pt, spacing: 2pt)
  set std.align(left)
  table(columns: study-cols, align: left + top,
    inset: (x, y) => (left: if x == 0 { 0pt } else { 2.4pt }, right: if x == study-cols.len() - 1 { 0pt } else { 2.4pt }, y: if y == 0 { 2.8pt } else { 1.75pt }),
    stroke: rules,
    table.header(..study-heads),
    ..part.map(study-cells.with(mark: mark)).flatten(), table.hline(stroke: 0.6pt + black))
}
// Rows grouped into as few parts as fit into `height`, all about equally tall. Needs context, because it measures.
#let study-parts(rows, height, width) = {
  // a citation can only be measured in a document that also prints it, so the LaTeX export uses a stand-in
  let sheet = if to-latex { study-sheet.with(mark: k => "Somebody et al. (2026a)") } else { study-sheet }
  let tall(part) = measure(block(width: width, sheet(part))).height
  let head = tall(())
  let each = rows.map(r => tall((r,)) - head)
  let k = calc.ceil(each.sum() / (height - head))
  let parts = ((),) * k
  let above = 0pt
  for (r, h) in rows.zip(each) {
    parts.at(calc.min(k - 1, calc.floor((above + h / 2) / each.sum() * k))).push(r)
    above += h
  }
  parts
}
#let study-table(name, rows, caption, notes: none, height: 590pt, width: 522pt) = if to-latex { metadata((is: "studies", name: name, rows: rows, caption: caption, notes: notes)) } else { context {
  let parts = study-parts(rows, height, width)
  for (i, part) in parts.enumerate() {
    let last = i == parts.len() - 1
    let sheet = [#study-sheet(part)#if last and notes != none { block(above: 4pt, text(size: 6.6pt, notes)) }]
    if i == 0 [#figure(sheet, kind: table, supplement: [Table], placement: top, scope: "parent", caption: caption)#label("tab:" + name)] else {
      place(top, float: true, scope: "parent", clearance: 14pt, block(width: 100%)[
        #context {
          let t = query(label("tab:" + name)).first()
          caption-text([Table #numbering(t.numbering, ..counter(figure.where(kind: table)).at(t.location())) (continued)], [])
        }
        #v(4pt, weak: true)
        #sheet
      ])
    }
  }
} }

// ---------------------------------------------------------------- document
#let initials(name) = { let p = name.split(" "); p.slice(0, -1).map(x => x.first() + ".").join("") + " " + p.last() }

#let elsevier(info: (:), abstract: none, body) = {
  let people = if anonymous { () } else { info.authors }
  let orcid(a) = link("https://orcid.org/" + a.orcid, box(baseline: 0.8pt, image("assets/orcid.png", width: 7.5pt, alt: "ORCID " + a.orcid)))
  let who = if anonymous [] else [#initials(people.first().name) et al.]

  set document(title: info.title, author: people.map(a => a.name), keywords: info.keywords, description: info.description)
  set page(
    width: 210mm, height: 280mm, columns: 2,
    margin: (left: 36.6pt, right: 36.6pt, top: 56pt, bottom: 54pt),
    header-ascent: 15pt, footer-descent: 18pt,
    header: context {
      if counter(page).get().first() > 1 {
        set text(size: 6.9pt, style: "italic")
        grid(columns: (1fr, auto), who, [#info.running])
      }
    },
    footer: context align(center, text(size: 7.2pt, str(counter(page).get().first()))),
  )
  set columns(gutter: 18pt)
  set text(font: serif, size: 8.3pt, fill: ink, lang: "en", region: "us", hyphenate: true, costs: (runt: 200%))
  set par(justify: true, leading: 0.6em, spacing: 0.6em, first-line-indent: 10pt)

  // headings: 1. Section, 2.1. Subsection, 2.1.1. Paragraph title
  set heading(numbering: "1.1.1.", supplement: [Section])
  show heading: set text(size: 8.6pt, hyphenate: false)
  show heading: set par(justify: false, leading: 0.5em)
  show heading.where(level: 1): it => block(above: 17pt, below: 9pt, sticky: true, text(weight: "bold")[#if it.numbering != none [#if it.supplement == [Appendix] [Appendix ]#counter(heading).display()#if it.supplement == [Appendix] [.]#h(4pt)]#it.body])
  show heading.where(level: 2): it => block(above: 14pt, below: 8pt, sticky: true, text(weight: "regular", style: "italic")[#counter(heading).display()#h(4pt)#it.body])
  show heading.where(level: 3): it => block(above: 11pt, below: 7pt, sticky: true, text(weight: "regular", style: "italic")[#counter(heading).display()#h(4pt)#it.body])

  // cross-references: Section 5.1, Fig. 3, Table 2, Eq. (1)
  show ref: it => {
    let e = it.element
    if e != none and e.func() == heading {
      let v = counter(heading).at(e.location())
      link(e.location(), if e.supplement == [Appendix] [Appendix~#numbering("A", v.first())] else [Section~#v.map(str).join(".")])
    } else if e != none and e.func() == figure {
      let c = counter(figure.where(kind: e.kind)).at(e.location())
      link(e.location(), [#e.supplement~#numbering(e.numbering, ..c)])
    } else if e != none and e.func() == math.equation {
      link(e.location(), [Eq.~(#counter(math.equation).at(e.location()).first())])
    } else { it }
  }
  show cite: set text(fill: blue)
  show cite.where(form: "prose"): it => { show "&": [and]; it }
  show link: set text(fill: blue)

  show figure.caption: it => context {
    let number = it.counter.display(it.numbering)
    align(left, if it.kind == table { caption-text([Table #number], it.body, below: true) } else { caption-text([Fig. #number.], it.body) })
  }
  show figure: set block(breakable: false)
  show bibliography: set block(breakable: false)   // also avoids an error in Typst 0.15 when a link is cut in two
  show figure.where(kind: table): set figure.caption(position: top)
  set figure(gap: 6pt)
  set place(clearance: 15pt)
  set math.equation(numbering: "(1)")
  set enum(indent: 6pt, body-indent: 5pt, spacing: 0.6em, numbering: "1.")
  set list(indent: 6pt, body-indent: 5pt, spacing: 0.6em, marker: [•])

  // ---- first page
  let spaced(s) = text(size: 7.4pt, tracking: 1.6pt, upper(s))
  place(top + left, scope: "parent", float: true, clearance: 16pt, block(width: 100%)[
    #set par(justify: false, first-line-indent: 0pt, leading: 0.5em, spacing: 0pt)
    #v(-22pt)
    #line(length: 100%, stroke: 0.5pt + soft)
    #block(above: 0pt, below: 0pt, width: 100%, fill: band, inset: (y: 13pt), align(center)[
      #text(size: 7.4pt)[Manuscript prepared for submission to]
      #v(7pt)
      #text(size: 16.5pt, info.journal)
      #v(8pt)
      #text(size: 7.4pt, info.date)
    ])
    #line(length: 100%, stroke: 2.6pt + black)
    #v(13pt)
    #text(size: 8pt)[Review article]
    #v(10pt)
    #block(width: 92%, par(leading: 0.42em, text(size: 15.2pt, hyphenate: false, info.title)))
    #if not anonymous [
      #v(12pt)
      #block(width: 94%, text(size: 10.6pt)[
        #people.enumerate().map(((i, a)) => box[#a.name#h(1.2pt)#super[#a.aff.split(",").map(k => "abcdef".clusters().at(int(k) - 1)).join(",")#if i == 0 [,\*]]#h(1.2pt)#orcid(a)]).join[, ]
      ])
      #v(7pt)
      #text(size: 6.8pt, style: "italic")[
        #info.affiliations.enumerate().map(((i, a)) => [#super(text(style: "normal", "abcdef".clusters().at(i))) #a]).join(linebreak())
      ]
    ]
    #v(11pt)
    #line(length: 100%, stroke: 0.5pt + soft)
    #v(7pt)
    #grid(columns: (27%, 1fr), column-gutter: 20pt, row-gutter: 5.5pt,
      spaced("Article info"), spaced("Abstract"),
      line(length: 100%, stroke: 0.4pt + soft), line(length: 100%, stroke: 0.4pt + soft),
      text(size: 7.3pt)[_Keywords:_ \ #info.keywords.join(linebreak())],
      text(size: 8pt, par(justify: true, leading: 0.54em, abstract)))
    #v(8pt)
    #line(length: 100%, stroke: 0.5pt + soft)
  ])
  if not anonymous {
    place(bottom + left, float: true, clearance: 10pt, block(width: 100%)[
      #set par(justify: false, first-line-indent: 0pt, leading: 0.5em)
      #set text(size: 6.9pt)
      #line(length: 24%, stroke: 0.4pt)
      #v(3pt, weak: true)
      \* Corresponding author. \
      _E-mail address:_ #link("mailto:" + info.email, info.email) (#initials(people.first().name)).
    ])
  }

  body
}
