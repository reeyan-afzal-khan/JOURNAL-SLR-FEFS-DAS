#import "../template.typ": *

#let part(title) = heading(level: 1, numbering: none, title)

#part[Declaration of competing interest]

#named[
  All four authors of this review are among the authors of one of the included studies @khan2026event, and Irving Vitra Paputungan is a co-author of a second one @rahaman2026deep. Mohd Safuwan Shahabudin and Irving Vitra Paputungan wrote one of the earlier reviews discussed in @sec:related @shahabudin2025systematic. Both included studies were scored by the same rules as the others, and @sec:limits reports the results without them. Part of the funding came from TotalEnergies EP Malaysia.
][
  The statement is part of the title page, which is kept apart from this manuscript for double anonymized review.
]

#part[Declaration of generative AI and AI-assisted technologies in the manuscript preparation process]

During the preparation of this work, the authors used Claude Opus 5.6 (Anthropic) in order to run the second round of database queries, to retrieve reports, to rate the records and code the full texts under a written codebook (@sec:method), to write the scripts that build the workbook, the figures and the tables, and to draft and edit the text. After using this tool, the authors reviewed and edited the content as needed and take full responsibility for the content of the published article.

#part[Data availability] <sec:data>

#named[
  All records, decisions, codes and comparisons, the scripts that build every table and figure, the twelve features as code and an interactive notebook are openly available at #link("https://github.com/reeyan-afzal-khan/JOURNAL-SLR-FEFS-DAS")[github.com/reeyan-afzal-khan/JOURNAL-SLR-FEFS-DAS] @khan2027dataset.
][
  All records, decisions, codes and comparisons, the scripts that build every table and figure, the twelve features as code and an interactive notebook accompany this manuscript as supplementary material. They will be placed in a public repository after the review.
] The supplementary files are: _Supplementary File 1_, the Excel workbook with every stage of the review, the codebook, the search strings and the PRISMA checklist; and _Supplementary File 2_, the scripts and the notebook.

// Appendices are lettered, and so are their tables: Table A.1, Table B.1.
#let appendix(letter, title) = {
  counter(figure.where(kind: table)).update(0)
  heading(level: 1, numbering: "A", supplement: [Appendix], title)
}
#counter(heading).update(0)

#[
  #set figure(numbering: x => "A." + str(x))
  #appendix("A", [Abbreviations]) <sec:abbreviations>

  @tab:abbreviations explains the short forms used in the text, the tables and the figures.

  #let short = (
  ([AE], [Autoencoder]),
  ([ANN], [Artificial neural network]),
  ([ANOVA], [Analysis of variance]),
  ([AUC], [Area under the curve]),
  ([AUROC], [Area under the ROC curve]),
  ([BA], [Balanced accuracy]),
  ([BJTU], [Beijing Jiaotong University, and its public data set]),
  ([BP], [Backpropagation]),
  ([CNN], [Convolutional neural network]),
  ([CWT], [Continuous wavelet transform]),
  ([DAS], [Distributed acoustic sensing]),
  ([DT], [Decision tree]),
  ([DTS], [Distributed temperature sensing]),
  ([DWT], [Discrete wavelet transform]),
  ([EC], [Exclusion criterion]),
  ([ECOC], [Error-correcting output codes]),
  ([EMD], [Empirical mode decomposition]),
  ([FAR], [False alarm rate]),
  ([FBE], [Frequency band energy]),
  ([FPGA], [Field-programmable gate array]),
  ([FPR], [False positive rate]),
  ([GAF], [Gramian angular field]),
  ([GAT], [Graph attention network]),
  ([GCN], [Graph convolutional network]),
  ([GMM], [Gaussian mixture model]),
  ([GRU], [Gated recurrent unit]),
  ([HOG], [Histogram of oriented gradients]),
  ([IMF], [Intrinsic mode function]),
  ([KAN], [Kolmogorov–Arnold network]),
  ([kNN], [k-nearest neighbors]),
  ([LSTM], [Long short-term memory]),
  ([MAE], [Masked autoencoder]),
  ([mAP], [Mean average precision]),
  ([MFCC], [Mel-frequency cepstral coefficient]),
  ([mIoU], [Mean intersection over union]),
  ([MLP], [Multilayer perceptron]),
  ([MTF], [Markov transition field]),
  ([OTDR], [Optical time-domain reflectometry]),
  ([PCA], [Principal component analysis]),
  ([PLS], [Partial least squares]),
  ([PRISMA], [Preferred Reporting Items for Systematic Reviews and Meta-Analyses]),
  ([PSD], [Power spectral density]),
  ([PZT], [Lead zirconate titanate, a piezoelectric material]),
  ([RDFT], [Redundant discrete Fourier transform]),
  ([RF], [Random forest]),
  ([RFE], [Recursive feature elimination]),
  ([RMS], [Root mean square]),
  ([ROC], [Receiver operating characteristic]),
  ([RP], [Recurrence plot]),
  ([RQ], [Research question]),
  ([SD], [Standard deviation]),
  ([SHAP], [Shapley additive explanations]),
  ([SST], [Synchrosqueezing transform]),
  ([STFT], [Short-time Fourier transform]),
  ([SVM], [Support vector machine]),
  ([SWiM], [Synthesis without meta-analysis]),
  ([TDR], [True detection rate]),
  ([TPR], [True positive rate]),
  ([t-SNE], [t-distributed stochastic neighbor embedding]),
  ([ViT], [Vision Transformer]),
  ([VMD], [Variational mode decomposition]),
  ([YOLO], [You only look once, an object detector]),
  )
  // three pairs of columns, read from top to bottom
  #let rows = calc.ceil(short.len() / 3)
  #tbl("abbreviations", wide: true, place: top, [Abbreviations.],
    notes: [Bi in front of GRU or LSTM means bidirectional. φ-OTDR is phase-sensitive OTDR. Names of published models are not listed.],
    (auto, 1fr, auto, 1fr, auto, 1fr),
    [Short], [Meaning], [Short], [Meaning], [Short], [Meaning],
    ..range(rows).map(r => range(3).map(c => short.at(r + c * rows, default: ([], [])))).flatten(),
  )
]

#[
  #set figure(numbering: x => "B." + str(x))
  #appendix("B", [Included studies]) <sec:appendix>

  @tab:studies lists the #n("included") studies with the codes behind the figures. The workbook holds all #n("fields") fields for each of them, together with the records that were left out and the reasons.

  // The long table is anchored here so that it follows the running text.
  #let studies = json("../data/studies.json")
  #let code(key) = studies.find(s => s.key == key).id
  #study-table("studies", studies, notes: [Type: H handcrafted, L learned, Hy hybrid. Test: 1 random or unspecified split, 2 separate recordings, events or periods, 3 new day, site, array or data set. Risk of bias: L low, U unclear, H high. Nine studies (#("gemeinhardt2023machine", "hu2024tff", "duan2025self", "zhang2025enhancing", "corsaro2026transformer", "huang2026direction", "tian2026monitoring", "wang2026stfmambaformer", "zhang2026research").map(code).join(", ", last: " and ")) appeared online one year before the year given here; @fig:landscape counts them in the earlier year.])[The included studies.]
]

#named[
  #part[Acknowledgments]

  Funding: This work was supported in part by the Center for Research in Data Science, Universiti Teknologi PETRONAS, and in part by TotalEnergies Exploration and Production (EP) Malaysia through the project Development of Predictive Analytics using Machine Learning Subsurface Carbon Dioxide (CO#sub[2]) Storage and Fluid Production [grant number 015MD0-166].
][]

#[
  #set par(justify: false)
  #show bibliography: set text(size: 7.3pt)
  #show bibliography: set par(leading: 0.46em, spacing: 0.52em)
  #bibliography("../references.bib", style: "../geodata-and-ai.csl", title: "References")
]
