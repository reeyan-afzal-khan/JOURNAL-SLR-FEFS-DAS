// The paper as LaTeX text. scripts/export_submission.py compiles this file and writes the
// submission folder from the result. It has no effect on the PDF that Typst makes.
//
// The function `out` walks through the finished document, with all numbers filled in,
// and returns LaTeX for each element. An element it does not know stops the export.
#import "template.typ": *
#import "main.typ": info

#let keys = read("references.bib").matches(regex("@\\w+\\{([^,\\s]+),")).map(m => m.captures.first())

// ---------------------------------------------------------------- characters
#let signs = (
  "\\": "\\textbackslash{}", "{": "\\{", "}": "\\}", "%": "\\%", "&": "\\&", "#": "\\#", "$": "\\$", "_": "\\_",
  "^": "\\textasciicircum{}", "~": "\\textasciitilde{}", "\u{a0}": "~", "–": "--", "—": "---", "−": "$-$",
  "→": "$\\rightarrow$", "×": "$\\times$", "≥": "$\\ge$", "≤": "$\\le$", "φ": "$\\varphi$", "Φ": "$\\Phi$",
  "µ": "\\textmu{}", "²": "$^2$", "…": "\\ldots{}", "“": "``", "”": "''", "‘": "`", "’": "'",
)
#let esc(s) = s.clusters().map(c => signs.at(c, default: c)).join(default: "")
#let math-signs = ("∑": "\\sum ", "∈": "\\in ", "≥": "\\ge ", "≤": "\\le ", "−": "-", "×": "\\times ", "·": "\\cdot ")

// Elements without a name of their own in Typst.
#let seq = [a *b*].func()
#let styled = text(size: 3pt)[a].func()
#let space = [ ].func()
#let sign = $x$.body.func()
#let step = counter("x").update(0).func()

// ---------------------------------------------------------------- formulas
#let formula(it) = {
  let f = it.func()
  if f == seq { it.children.map(formula).join(default: "") }
  else if f == space { " " }
  else if f == h { "\\quad " }
  else if f == math.lr { formula(it.body) }
  else if f == math.frac { "\\frac{" + formula(it.num) + "}{" + formula(it.denom) + "}" }
  else if f == math.attach {
    formula(it.base)
    if it.has("b") { "_{" + formula(it.b) + "}" }
    if it.has("t") { "^{" + formula(it.t) + "}" }
  }
  else if f == sign or f == text { math-signs.at(it.text, default: it.text) }
  else { panic("no LaTeX rule for this part of a formula: " + repr(it)) }
}

// ---------------------------------------------------------------- tables
// The first element of a kind inside some content.
#let find(it, kind) = {
  if type(it) != content { return none }
  if it.func() == kind { return it }
  for name in ("child", "body") {
    if it.has(name) { let r = find(it.at(name), kind); if r != none { return r } }
  }
  if it.has("children") { for c in it.children { let r = find(c, kind); if r != none { return r } } }
  none
}

// The note that is printed below a table, if there is one.
#let note-of(it) = {
  if type(it) != content { return none }
  if it.func() == metadata { return if it.value.is == "notes" { it.value.body } }
  for name in ("child", "body") {
    if it.has(name) { let r = note-of(it.at(name)); if r != none { return r } }
  }
  if it.has("children") { for c in it.children { let r = note-of(c); if r != none { return r } } }
  none
}
#let below(out, notes) = if notes != none { "\n\par\\vspace{3pt}{\\notefont " + out(notes).trim() + "\\par}" } else { "" }

// Column types: shares of the free width (fr) become X, fixed widths p, the rest l or r.
#let spec(cols, al) = {
  let shares = cols.filter(c => type(c) == fraction)
  let total = shares.sum(default: 1fr)
  cols.enumerate().map(((i, c)) => {
    let a = if type(al) == function { al(i, 1) } else { al }
    let flush = type(a) == alignment and a.x == right
    if type(c) == fraction {
      ">{\\hsize=" + str(calc.round(c / total * shares.len(), digits: 4)) + "\\hsize\\linewidth=\\hsize" + (if flush { "\\raggedleft" } else { "\\raggedright" }) + "\\arraybackslash}X"
    } else if type(c) == length { ">{\\raggedright\\arraybackslash}p{" + str(calc.round(c.pt() - 4.8, digits: 2)) + "bp}" }
    else if flush { "r" } else { "l" }
  }).join()
}

#let tabular(out, t) = {
  let head = ()
  let cells = ()
  for c in t.children {
    if c.func() == table.header { head = c.children } else if c.func() == table.cell { cells.push(c) }
  }
  let row(r) = r.map(c => out(c.body).trim()).join(" & ")
  "\\begin{tabularx}{\\linewidth}{@{}" + spec(t.columns, t.at("align", default: left)) + "@{}}\n\\toprule\n"
  head.map(c => out(c.body).trim()).join(" & ")
  " \\\\\n\\midrule\n"
  cells.chunks(t.columns.len()).map(row).join(" \\\\\n")
  " \\\\\n\\bottomrule\n\\end{tabularx}"
}

// Without "!", so that wide floats leave room for more than a few lines of text on their page.
#let put(kind, wide, inner, place: auto) = {
  let env = kind + if wide { "*" }
  let place = if place != auto { place } else if wide { "t" } else { "!t" }
  "\n\\begin{" + env + "}[" + place + "]\n" + inner + "\n\\end{" + env + "}\n"
}

// ---------------------------------------------------------------- everything else
#let join-items(out, kids) = {
  let s = ""
  let open = none       // the list that is being written
  let new-par = false   // whether a blank line follows it
  for k in kids {
    let f = k.func()
    let env = if f == list.item { "itemize" } else if f == enum.item { "enumerate" }
    if env != none {
      if open != env {
        if open != none { s += "\n\\end{" + open + "}" }
        s += "\n\\begin{" + env + "}"
        open = env
      }
      s += "\n\\item " + out(k.body).trim()
      new-par = false
    } else if open != none and (f == space or f == parbreak) {
      if f == parbreak { new-par = true }
    } else {
      if open != none { s += "\n\\end{" + open + "}\n" + if new-par { "\n" }; open = none }
      s += out(k)
    }
  }
  if open != none { s += "\n\\end{" + open + "}\n" }
  s
}

#let out(it) = {
  if it == none { return "" }
  if type(it) == str { return esc(it) }
  if type(it) != content { return esc(str(it)) }
  let f = it.func()
  let mark = if it.has("label") { "\\label{" + str(it.label) + "}" } else { "" }
  if f == seq { join-items(out, it.children) }
  else if f == styled { out(it.child) }
  else if f == space { " " }
  else if f == parbreak { "\n\n" }
  else if f == linebreak { "\\\\\n" }
  else if f == text or f == sign { esc(it.text) }
  else if f == smartquote { "'" }
  else if f == strong { "\\textbf{" + out(it.body) + "}" }
  else if f == emph { "\\emph{" + out(it.body) + "}" }
  else if f == sub { "\\textsubscript{" + out(it.body) + "}" }
  else if f == super { "\\textsuperscript{" + out(it.body) + "}" }
  else if f == raw { "\\texttt{" + esc(it.text) + "}" }
  else if f == link { if type(it.dest) == str { "\\href{" + it.dest + "}{" + out(it.body) + "}" } else { "\\hyperref[" + str(it.dest) + "]{" + out(it.body) + "}" } }
  // \citet* prints the long form of the names, which has "and" in place of "&"
  else if f == cite { (if it.at("form", default: "normal") == "prose" { "\\citet*{" } else { "\\citep{" }) + str(it.key) + "}" }
  else if f == ref {
    let t = str(it.target)
    if t in keys { "\\citep{" + t + "}" }
    else if t.starts-with("fig:") { "Fig.~\\ref{" + t + "}" }
    else if t.starts-with("tab:") { "Table~\\ref{" + t + "}" }
    // the class already puts "Appendix" in front of the letter
    else if t in ("sec:abbreviations", "sec:appendix") { "\\ref{" + t + "}" }
    else if t.starts-with("sec:") { "Section~\\ref{" + t + "}" }
    else if t.starts-with("eq:") { "Eq.~(\\ref{" + t + "})" }
    else { panic("unknown reference: " + t) }
  }
  else if f == math.equation {
    if it.at("block", default: false) { "\n\\begin{equation}\n" + formula(it.body) + mark + "\n\\end{equation}\n" } else { "$" + formula(it.body) + "$" }
  }
  else if f == heading {
    let level = it.at("level", default: it.at("depth", default: 1))
    if level == auto { level = it.depth }
    let star = if it.at("numbering", default: auto) == none { "*" }
    if it.at("supplement", default: auto) == [Appendix] { "\n\n%APPENDIX%" }
    "\n\n\\" + ("section", "subsection", "subsubsection").at(level - 1) + star + "{" + out(it.body) + "}" + (if star != none and mark != "" { "\\phantomsection" }) + mark + "\n"
  }
  else if f == figure {
    let wide = it.at("scope", default: "column") == "parent"
    let title = "\\caption{" + out(it.caption.body) + "}" + mark
    if it.kind == table { put("table", wide, title + "\n\\tablefont\n" + tabular(out, find(it.body, table)) + below(out, note-of(it.body))) }
    else { put("figure", wide, "\\centering\n\\includegraphics[width=\\linewidth]{" + it.body.source + "}\n" + title) }
  }
  else if f == bibliography { "\n\n%BIBLIOGRAPHY%\n" }
  else if f == metadata {
    let v = it.value
    if v.is == "studies" {
      let height = float(sys.inputs.at("study-height", default: "520")) * 1pt
      let parts = study-parts(v.rows, height, 522pt)
      parts.enumerate().map(((i, part)) => {
        let title = if i == 0 { "\\caption{" + out(v.caption) + "}\\label{tab:" + v.name + "}" } else { "\\addtocounter{table}{-1}\\def\\theHtable{part" + str(i) + "}\n\\caption{" + out(v.caption) + " (continued)}" }
        put("table", true, title + "\n\\studyfont\n" + tabular(out, find(study-sheet(part), table)) + if i == parts.len() - 1 { below(out, v.notes) }, place: "!tp")
      }).join()
    } else { panic("unknown metadata: " + repr(v.is)) }
  }
  else if f in (h, v, colbreak, pagebreak, step) { "" }
  else { panic("no LaTeX rule for " + repr(f)) }
}

// ---------------------------------------------------------------- result
#context {
  let parts = ("01-introduction", "02-related", "03-method", "04-landscape", "05-extraction", "06-selection", "07-keep", "08-discussion", "09-conclusion", "10-back")
  let result = (
    title: esc(info.title),
    journal: esc(info.journal),
    keywords: info.keywords.map(esc),
    authors: info.authors,
    affiliations: info.affiliations.map(esc),
    email: info.email,
    abstract: out(include "sections/00-abstract.typ").trim(),
    body: parts.map(p => out(include ("sections/" + p + ".typ"))).join("\n\n"),
  )
  html.elem("pre", attrs: (id: "paper"), json.encode(result, pretty: false))
  // every work as it is cited, in brackets and as part of a sentence
  let cited = (result.abstract + result.body).matches(regex("\\\\cite[pt]\\*?\\{([^}]+)\\}")).map(m => m.captures.first()).dedup()
  for k in cited { html.elem("p", attrs: (id: "cite-" + k), [#cite(label(k))#html.elem("i")[]#cite(label(k), form: "prose")]) }
}
#bibliography("references.bib", style: "geodata-and-ai.csl")
