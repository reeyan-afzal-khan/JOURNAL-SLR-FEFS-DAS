#import "../template.typ": *

= Methodology <sec:method>

The review has two parts. A map of the field describes who publishes what and where, and a systematic review answers the research questions. Both run on one Excel workbook, so every number in this paper can be traced to a row. The structure follows the open workflow of #by("alselwi2024rnn"), who reviewed recurrent networks with a chain of spreadsheets and charts. We added sheets for feature evidence, within-study comparisons, model sizes, geo-disciplines and two sensitivity checks.

== Mapping knowledge domains

Knowledge-domain mapping turns publication records into a picture of a field @chen2017science @zupic2015bibliometric. For each included study we recorded the year in which it first appeared, the venue, publisher, authors, first affiliation, countries of all affiliations and application area, and charted them from the workbook. The map in @sec:landscape describes the included studies, not the whole DAS literature. It gives context and is not used as evidence for any feature.

== Systematic literature review

The review follows PRISMA 2020 @page2021prisma and its extension for searches, PRISMA-S @rethlefsen2021prisma, together with established practice for reviews in engineering @kitchenham2009systematic. The protocol was not registered. @fig:prisma shows the flow of records, and the completed PRISMA checklist is in the workbook.

=== Identification
Searches ran in two rounds (@tab:sources). On April 10, 2026, the authors queried Web of Science, Scopus and IEEE Xplore for open-access papers in English from 2020 to 2025. The search string joins four groups of terms with AND: the sensor, the representation, the learning method and the application (@tab:terms). The second round, on December 27, 2026, covered OpenAlex @priem2022openalex and Europe PMC and extended the window to the day of the search. It also added queries aimed at feature selection, Transformers and lightweight models, which the first string had reached only in part. The two rounds returned #n("identified") records, #n("duplicates") of them duplicates. Google Scholar was left out because its result lists cannot be filtered or reproduced reliably.

#fig("prisma", wide: true, alt: "PRISMA flow diagram from 878 records to 134 included studies")[PRISMA 2020 flow of records. Open access was a condition for screening, so records without a free full text leave the flow early. #drawn]

#tbl("sources", [Sources searched.],
  notes: [The full search strings are in the workbook.],
  (1.5fr, 1.35fr, 1.9fr, auto), align: (left, left, left, right),
  [Source], [Date], [Fields searched], [Records],
  [Web of Science], [Apr. 10, 2026], [Topic], [#n("by_database/Web of Science")],
  [Scopus], [Apr. 10, 2026], [Title, abstract, keywords], [#n("by_database/Scopus")],
  [IEEE Xplore], [Apr. 10, 2026], [All metadata], [#n("by_database/IEEE Xplore")],
  [OpenAlex, four queries], [Dec. 27, 2026], [Title, abstract], [#n("by_database/OpenAlex")],
  [Europe PMC, three queries], [Dec. 27, 2026], [Title, abstract], [#n("by_database/Europe PMC")],
  [*Total*], [], [], [*#n("identified")*],
)

#tbl("terms", [Groups of search terms.],
  notes: [Terms within a group are joined by OR, and groups by AND.],
  (0.9fr, 3.2fr),
  [Group], [Main terms],
  [Sensor], [distributed acoustic sensing, DAS, φ-OTDR, phi-OTDR, coherent OTDR, distributed vibration sensing, Rayleigh backscatter\*],
  [Representation], [feature extraction, feature selection, dimensionality reduction, time-frequency, wavelet\*, spectrogram\*, MFCC, STFT, empirical mode decomposition, statistical feature\*, principal component analysis, autoencoder\*],
  [Learning], [machine learning, deep learning, neural network\*, CNN, LSTM, random forest, SVM, XGBoost, transformer\*, classif\*, pattern recognition],
  [Application], [intrusion, traffic, vehicle, railway, pipeline, leak, perimeter, structural health, seismic\*, event detection, anomaly, threat, fault, vibration classif\*],
  [Round 2 only], [separate queries for feature selection and importance; Transformers and self-attention; lightweight, compressed, explainable or embedded models],
)

=== Screening
Every extraction had to be checkable against the full text, so only open-access papers were eligible. That rule removed #n("closed") of the #n("unique") unique records. It is the largest filter in this review, and @sec:limits returns to it. The remaining #n("screened") titles and abstracts were rated on two questions. Does the work use optical DAS data and a model learned from data? Does it report a feature set, a signal representation, a selection step or the efficiency of the model? Each answer scored 0, 0.5 or 1. A record passed with a total of at least 1.5 and no exclusion code (@tab:criteria). This step excluded #n("excluded_screening") records, #n("codes_screening/EC2") of them because they were preprints, reviews, theses or other items that are not peer-reviewed primary papers.

#tbl("criteria", [Exclusion criteria and their effect.],
  notes: [The last code applies only after full-text reading.],
  (auto, 3fr, 0.95fr, 0.8fr), align: (left, left, right, right),
  [Code], [Excluded when the paper], [Abstract], [Full text],
  [EC1], [does not use optical DAS data], [#n("codes_screening/EC1")], [#n("codes_fulltext/EC1")],
  [EC2], [is not a peer-reviewed primary journal or conference paper], [#n("codes_screening/EC2")], [0],
  [EC3], [is not in English], [#n("codes_screening/EC3")], [#n("codes_fulltext/EC3")],
  [EC4], [only restores or denoises the signal], [#n("codes_screening/EC4")], [0],
  [EC5], [has no model learned from data], [#n("codes_screening/EC5")], [#n("codes_fulltext/EC5")],
  [EC6], [does not describe a representation that can be coded], [#n("codes_screening/EC6")], [0],
  [EC7], [is an earlier report of an included study], [0], [#n("codes_fulltext/EC7")],
  [EC8], [scores below 2.5 of 4 for quality], [–], [#n("codes_fulltext/EC8")],
  [*Total*], [], [*#n("excluded_screening")*], [*#n("excluded_fulltext")*],
)

=== Eligibility
Screening left #n("sought_db") reports, and reference lists and hand searching added #n("sought_other"). We obtained the full text of #n("assessed") of these #n("sought"). Where a host refused a script, we opened its reports one at a time in a browser, some of them through a university subscription. The other #n("not_retrieved") could not be retrieved, #n("refused") of them because the host asks for proof that the reader is human. Five of the included studies have a free copy behind such a check, and for these we read the published version through the subscription. Each full text was scored on the four questions in @tab:quality, and papers below 2.5 of 4 were dropped. The workflow we followed used a bar of 3.5. We set a lower one and kept the score as a variable, because weak reporting is itself a finding. One paper fell under EC1 at this stage because all of its signals were simulated. After #n("excluded_fulltext") exclusions, #n("included") studies remained; #n("qa/4.0") of them scored 4.0 and #n("qa/3.5") scored 3.5.

#tbl("quality", [Quality questions and scores of the included studies.],
  notes: [The three columns on the right count studies.],
  (0.95fr, 2.9fr, auto, auto, auto), align: (left, left, right, right, right),
  [Item], [Full mark when], [1], [0.5], [0],
  [Objectives], [the task and the research aim are explicit], [#n("qa_items/Objectives/1")], [0], [0],
  [Methodology], [data, features, model and split can be followed], [#n("qa_items/Methodology/1")], [#n("qa_items/Methodology/0.5")], [0],
  [Limitations], [the limits of the work are discussed], [#n("qa_items/Limitations/1")], [#n("qa_items/Limitations/0.5")], [#n("qa_items/Limitations/0")],
  [Findings], [claims are backed by reported results], [#n("qa_items/Findings/1")], [#n("qa_items/Findings/0.5")], [0],
)

=== Data extraction
For each included study we filled #n("fields") fields on the data, preprocessing, segmentation, features, selection, model, validation, results and limitations. Five codes matter most for the synthesis:

- _Feature type_ is handcrafted when every model input is a designed descriptor, learned when the network derives its features from the signal or an image of it, and hybrid when both are combined.
- _Feature domain_ names what the features describe: time, frequency, time–frequency, wavelet, cepstral, mode decomposition, spatial, spatiotemporal image, entropy, or a learned representation. A study can have several.
- _Selection class_ names any step that removes inputs, shrinks the model or shows which inputs it relies on.
- _Validation level_ records how far the test data lie from the training data. Level 1 is a random or unspecified split. Level 2 holds out whole recordings, events or periods. Level 3 tests on another day, site, array or data set.
- _Geo-discipline_ names what a study asks of the ground or of a structure in it, from earthquakes to voids under a track. Studies on people, fences or public event sets get no such code, and a study can have two.

#ind Risk of bias was rated high when we found a specific leakage route or a very small test set, low when held-out recordings or an external test support the main result, and unclear otherwise.

=== Synthesis
The studies use different events, classes and metrics, so a meta-analysis would average numbers that do not measure the same thing. We used two methods that avoid this and report them under the SWiM guideline for synthesis without meta-analysis @campbell2020synthesis.

The first counts the direction of effect @mckenzie2019synthesizing. Each finding about a feature family was coded as supporting, neutral or against, with the kind of evidence behind it. This gave #n("evidence_n") findings from #n("evidence_studies") studies. For a family $f$ with $S$ supporting, $N$ neutral and $A$ opposing findings, the support share is
$ s_f = S_f / (S_f + N_f + A_f). $ <eq:share>
A family covered by at least three studies is rated _keep_ when $s_f >= 0.7$, _discard first_ when opposing findings make up at least half and outnumber the supporting ones, and _conditional_ otherwise. Families with fewer than three studies get no verdict. Wilson intervals at the 95% level @wilson1927probable show how little evidence some families have. Since the bar of 0.7 is a choice, we repeated the verdicts with bars from 0.6 to 0.8.

The second method compares values inside one study. We extracted #n("pairs_n") pairs from #n("pairs_studies") studies in which the authors changed one element and kept the rest fixed as far as the paper shows, for example the same network with and without spatial features. Changes are signed so that a positive value always means better. Several pairs can come from one paper and are not independent, so we report medians twice: over all pairs, and with one value per study, which is the median of its pairs. For kinds of comparison covered by at least six studies, the ranks of these values also give a 95% interval for the median that assumes nothing about their distribution. We ran no significance tests.

Model size gets a rule of its own, because a pair picked by hand can prove either side. Size and score of at least two networks are stated in #n("sizes/studies") studies, for #n("sizes/networks") networks in all. In each of their experiments we took all pairs that differ at least fivefold in size and kept the one with the highest mean score, which favors neither the small nor the large network. We also noted whether the small one was the study's own proposal.

=== Automation
The second round of searching, the retrieval of reports, the ratings and the data extraction were carried out with a large language model, Claude Opus 5.6 (Anthropic), that worked from the written codebook and the full texts. Each decision is stored with its score and code, and each compared value with the table or figure it came from, so a reader can check or overturn it. The workbook has blank columns for a second reviewer. An independent second screening has not been done, and we therefore report no agreement statistic such as Cohen's kappa @cohen1960coefficient.

== Visualization and reproducibility

All charts are drawn from the workbook by Python scripts that use Matplotlib and were written with the same language model. No image was made by a generative image tool. The counts in the text are read from the workbook when the paper is compiled. Changing a code in the workbook changes the figure, the table and the sentence that depend on it. The workbook, the scripts and an interactive notebook accompany the paper (see Data availability).
