#import "../template.typ": *

= Discussion (RQ4) <sec:discussion>

The scorecard says what to compute. This section asks how far the numbers behind it can be trusted, whether the models would work elsewhere, and what a small DAS system should look like. @tab:findings puts the main findings beside our confidence in each.

#fig("validation", alt: "Stacked bars per year for the test protocol and for data availability")[Tests and data by year. (a) Distance between training and test data. (b) Availability of the data.]

#tbl("findings", wide: true, [Main findings and confidence.],
  notes: [High: findings agree across at least four application areas, and some were tested on recordings held out. Moderate: they agree, but rest on few studies, random splits or weak baselines. Low: they conflict, or come from four studies or fewer.],
  (2.5fr, 2.6fr, auto, 2.7fr),
  [Finding], [Evidence], [Confidence], [Main reason for doubt],
  [Energy in the source band is worth keeping], [#n("score/Band energy in the source band/supports") of #n("score/Band energy in the source band/n") findings, #w("score/Band energy in the source band/areas_for") areas; better in #n("pairs/Band or mode choice/better") of #n("pairs/Band or mode choice/n") comparisons], [High], [The useful band shifts with the site and the instrument],
  [Spatial context helps, up to the width of the event], [#n("score/Spatial and cross-channel context/supports") of #n("score/Spatial and cross-channel context/n") findings, #w("score/Spatial and cross-channel context/areas_for") areas; better in #n("pairs/Spatial context/better") of #n("pairs/Spatial context/n") comparisons], [High], [Part of the gain can identify the recording],
  [Scores fall on new data], [Loss in #n("pairs/Transfer to new data/worse") of #n("pairs/Transfer to new data/n") comparisons; the median is a loss in all #w("pairs/Transfer to new data/studies") studies], [High], [The change runs from −81.5 to +8.3 points, and the four gains come from one easier test set],
  [Small networks built for the task keep up with large ones], [#n("sizes/own/held") of #n("sizes/own/n") pairs won or tied, largest deficit #pts("sizes/own/low") points; small baselines lost #n("sizes/other/worse") of #n("sizes/other/n")], [Moderate], [Authors tune their own design with more care; mostly random splits],
  [Learned features beat handcrafted ones on familiar data], [#n("pairs/Handcrafted vs learned/better") of #n("pairs/Handcrafted vs learned/n") comparisons, #n("pairs/Handcrafted vs learned/studies") studies], [Moderate], [Weak baselines; on held-out recordings the order reversed in one study and held in another],
  [A compact learned code pays when labels are few], [#n("score/Learned compact code/supports") of #n("score/Learned compact code/n") findings, #w("score/Learned compact code/areas_for") areas], [Moderate], [One finding short of the keep list; three are neutral],
  [Sub-bands outside the source band can go], [#n("score/Sub-bands outside the source band/against") of #n("score/Sub-bands outside the source band/n") findings, #w("score/Sub-bands outside the source band/areas") areas], [Moderate], [Seven of the eleven findings are indirect and come from full pipelines],
  [A selected subset costs a few points], [Worse in #n("pairs/Feature selection/worse") of #n("pairs/Feature selection/n") comparisons], [Low], [Four studies, and the opposite on unseen arrays in another],
  [Spectral phase can go], [#n("score/Phase components/against") of #n("score/Phase components/n") findings], [Low], [Four studies, and one of them disagrees],
  [Marks of the location should stay out], [All #n("score/Location and acquisition identity/n") findings], [Low], [Two of them argue from the design and not from a test],
  [Random splits inflate scores], [#n("pairs/Split protocol/better") of #n("pairs/Split protocol/n") comparisons], [Low], [Two studies#named[, both with authors of this review][], though work in other fields agrees],
)

== Robustness

Reported scores are too high to tell methods apart. Of the #n("accuracy/n") studies that state an accuracy, #n("accuracy/ge95") reach at least 95%, and the median is #n("accuracy/median")%. With so little room left, a better idea can no longer show that it is better.

Most tests are also easy ones. In #n("level/Level 1: random or unspecified split") studies the test data were drawn at random from the same recordings as the training data, or the paper does not say how they were chosen (@fig:validation). #N("level/Level 2: separate recordings, events or times") studies held out whole recordings, events or periods, and #n("level/Level 3: new day, site, array or data set") tested on another day, site, array or data set. The habit is changing: #n("strict_year/2026") of the #n("years/2026") studies from 2026 used one of these stricter tests, against #n("strict_year/2025") of #n("years/2025") in 2025.

Random splits are a particular problem for DAS because its samples are not independent. Windows overlap, neighboring channels record the same event, and one session yields hundreds of samples. #by("khan2026event") traced the raw data behind each window of the campus set of #by("tomasov2025comprehensive"). Under a random split all 43,976 test windows shared raw samples with the training set. With blocks of time held out none of 31,028 did, and six networks lost between 6 and 26 points (@fig:generalization, a) @khan2026event. The BJTU benchmark has a milder form of the problem, since 423 of its 441 recording sessions appear in both the training and the test folder. Leakage of this kind has been documented across the sciences @kapoor2023leakage, and splitting by block or group is the known remedy @roberts2017cross.

Rare classes can vanish behind the average. In a study of optical links, plain accuracy hid a gap of 24 points to balanced accuracy @ribeiro2026generalizable. On a rail test loop where nine of ten samples belonged to one class, a nearest-neighbor classifier reached an accuracy of 98% and an F1 score of 31 @rahman2024remote. A network rewarded for the average will also take whatever shortcut the data offer @geirhos2020shortcut, and in DAS the recording itself is a tempting one.

A model in the field will also meet events that nobody showed it, and two studies have tested this. A network that named four known intrusions at 99.92% could hardly tell an unknown event from them by its own confidence, with an area under the receiver operating characteristic curve (AUROC) of 0.70. A discriminator trained on its features reached 0.99 @zhou2025layer. When an event type was described only in words, 42% of its samples were recognized @shi2024event.

== Transferability

#fig("generalization", wide: true, alt: "Two dumbbell charts comparing scores under different test protocols and on new data")[What a stricter test does to the score. (a) Six models on the campus data set: the published accuracy, the same model under a random split, and under a split by blocks of time, all from @khan2026event; GAT and GCN are graph attention and graph convolutional networks. (b) Eleven comparisons of familiar and new data; twelve more are in @fig:second-site. The scores in (b) are accuracies, except for an F1 score in the study by #by("corsaro2026transformer").]

#N("pairs/Transfer to new data/worse") of the #n("pairs/Transfer to new data/n") comparisons with new data show a loss (@fig:generalization, b, and @fig:second-site). The median loss is #pts("pairs/Transfer to new data/median") points and the range is wide. One week later at the same site, the best model of #by("ge2022high") lost 0.7 points and another network in the same paper 32.9. A second site cost 4.2 points in each of two studies @luo2025real @han2025explainable. Between two public data sets recorded with different systems, accuracy on four shared classes fell to 14.41%, which is worse than guessing @khan2026event.

The widest test of this kind trained twelve networks on microseismic windows from one stimulated well and applied them, unchanged, at another geothermal site @rahaman2026deep. At home they lay within 11 points of each other, between 86.0 and 96.8% balanced accuracy (@fig:second-site). Away from home, four stayed at 98.9% or higher and five fell to 52.7% or less, which is guessing. The order at home said little about the order away: the Conformer came third at home and seventh at the second site. Yet ten of the twelve still ranked events above noise, with an AUROC of at least 0.95. What broke was mostly the fixed threshold and not the features, and a few labeled windows from the new site could show that before a system goes live. The gains of the four need a caveat from the authors themselves. Their second set is nearly balanced and taken from a catalog, which makes it easier than the first.

The models that held up in the other studies have something in common. They describe the event rather than the recording, through the covariance between channels @han2025explainable or through time–space patches @ge2022high, or they learned from a larger teacher and not from hard labels alone @luo2025real. Simulation is a newer route. #by("wan2026physics") trained on fault signals generated from physics, moved the network from a test site to belt conveyors in the field, and reached 91.8% accuracy although neither site had supplied a fault recording.

#fig("second-site", alt: "Dumbbell chart of twelve networks at the site of their training data and at a second site; five fall to about 50 percent")[Twelve networks at home and at a second geothermal site, without any tuning there @rahaman2026deep. All decide at a threshold of 0.5. GRU: gated recurrent unit; LSTM: long short-term memory; S4 and Mamba are state-space models.]

Units matter as well. Gauge length, channel spacing and pulse rate differ between interrogators, so a feature expressed in hertz and meters has a better chance of traveling than one expressed in samples and channel numbers. Two test designs answer the question of transfer directly: rotating the location that is left out, as #by("tejedor2021multi") did over six sites, and holding out whole arrays @rodriguez2025automatic. One of them should be the norm.

== Real-time deployment

Claims of real-time operation are frequent and hard to compare. Of the #n("included") studies, #n("latency_reported") report a latency, #n("params_reported") a parameter count and #n("both_reported") both. The latencies run from 0.027 ms on a desktop graphics card @kozmin2025semi to 610 ms for a pair of large image networks with their inputs @hu2024tff. The windows behind them differ in size, and some include feature extraction while others start after it. We found four studies that ran a model on hardware meant for the field, two on FPGAs @luo2023real @luo2025real and two on Jetson boards @zhang2026lightweight @khan2026event. An optical processor on a laboratory bench looks further ahead. It computed the convolution with light and lost 3.3 points against electronics @yu2025time.

One result corrects a common belief. Designed features are not light by nature. Computing 1,002 descriptors took 122.5 to 144.6 ms per window on a Jetson board and classifying them less than 0.2 ms, while networks that read the raw window needed 0.16 to 5.67 ms @khan2026event. In excavator detection a CNN took 34 µs per sample, and features with a small network 555 µs @bublin2021event. In idler diagnosis, 68 of 73 ms went into decomposing the signal and 3 ms into the network @xia2026otdr. Only against very large networks do designed features win on time, at 10 against 98 ms per image in one study @yang2023real. The cost sits in the extraction. Dropping a whole feature family therefore saves more than shrinking the classifier, and a few band energies, which share one Fourier transform, are the cheapest designed input there is.

False alarms decide whether a system stays switched on, yet only #n("metrics/False or nuisance alarms") studies report them. Small rates become large numbers in continuous monitoring. On a highway that yields about 135,000 samples per kilometer and day, a false positive rate of 1% means 1,350 alarms to check. Accuracy does not show the problem. When background windows outnumbered bird calls by a hundred to one, a detector stayed as accurate as before, at almost 98%, but its precision fell from 97.8 to 30.5%: seven of ten alarms were false @fan2026deep. #by("lyu2026rockfall") asked a spatial and a spectral model to agree, which cut the rate from 2.3% for either model alone to 0.058%, fewer than 80 alarms. #by("bublin2021event") brought a CNN below one false alarm a month with a few rules, for example that an excavator does not move along the fiber while it digs. Neither step needed a larger network.

== Interpretability

Opacity was the second price of large models named in the introduction, and the included studies do little about it. Four use SHAP to explain a model or rank its inputs @han2025explainable @rodriguez2025automatic @khan2026event @sawi2026rapid. We found none that asked operators whether an explanation helped them. Rankings also need a check on their stability, because two training runs can order correlated features differently @kalousis2007stability.

A small set of physical features changes the question. An operator can see whether the energy between 1 and 10 Hz rose on a few neighboring channels, and no explanation method has to be trusted. #by("zhang2025enhancing") show how far this can go: a tree of four decisions, each on one or two named features, told five events apart at 97.02%. We regard this as the best argument for a small feature set, ahead of the milliseconds it saves.

== What the evidence means for geo-disciplines <sec:geo>

#tbl("geo", wide: true, [Evidence by geo-discipline.],
  notes: [Held out counts the studies whose test data come from other recordings, events, days or sites. #N("geo_twice") studies appear in two rows. MFCC: mel-frequency cepstral coefficients; RMS: root mean square.],
  (1.15fr, auto, auto, 4.1fr, 2.1fr), align: (left, right, right, left, left),
  [Geo-discipline], [Studies], [Held out], [Inputs that carried the result], [What is still open],
  [Buried pipelines and cables], [#n("geo/Buried pipelines and cables/n")], [#n("geo/Buried pipelines and cables/strict")], [The 1–10 Hz band separated excavators from other sources @bublin2021event. The covariance between channels kept 94.2% accuracy at another site, against 68.2% without it @han2025explainable], [False alarms on continuous recordings, in other soils],
  [Geophysics], [#n("geo/Geophysics/n")], [#n("geo/Geophysics/strict")], [Power at 0.2–0.5 Hz ranked first for large earthquakes @sawi2026rapid. Seven spatial descriptors were worth 7.0 points @gkontzis2026hybrid, and windows of 10 s instead of 5 s gained 4.9 @zhan2024with], [A phase picker lost 11 points of F1 on another array @corsaro2026transformer, and eight of twelve networks lost at a second geothermal site @rahaman2026deep],
  [Wells and storage], [#n("geo/Wells and storage/n")], [#n("geo/Wells and storage/strict")], [The band below 2 Hz cut the error in downhole pressure from 14.2 to 4.7 psi @ekechukwu2021well. The number and timing of responding channels, without any amplitude, sorted microseismic triggers @almukhametov2026argus. A network on time–depth windows found five times as many events as a trigger on signal level @yu2024daseventnet], [A threshold that holds at the next well],
  [Mining and bulk handling], [#n("geo/Mining and bulk handling/n")], [#n("geo/Mining and bulk handling/strict")], [One decomposed mode instead of the whole signal raised the F1 score from 82.1 to 99.1 @xia2026otdr, and its energy beat broadband RMS by 10.0 points @liu2026full. A network trained on simulated faults reached 91.8% in the field @wan2026physics], [More than a few recorded faults],
  [Rockfall], [#n("geo/Rockfall/n")], [#n("geo/Rockfall/strict")], [Rockfall at 40–70 Hz stood apart from traffic below 20 Hz, and two models that had to agree cut false alarms from 2.3% to 0.058% @lyu2026rockfall], [Natural events; the falls in this study were staged],
  [Tunnels], [#n("geo/Tunnels/n")], [#n("geo/Tunnels/strict")], [Weighting neighboring channels added 8.4 to 14.6 points @han2025abnormal. Fourteen components of 31 parameters gained 2.0 @yuan2024intrusion], [More than one tunnel per study],
  [Track bed], [#n("geo/Track bed/n")], [#n("geo/Track bed/strict")], [Band powers chosen for the defect gained 8.4 points over a general set @li2024detection. In another study the raw signal beat 33 features by 5.5 @he2023defect], [Which of the two holds on a line that was left out],
  [Marine cables], [#n("geo/Marine cables/n")], [#n("geo/Marine cables/strict")], [In a wave tank, a projection of the band below 4 Hz gave the length of a free span with an error of 1.20 m @mishima2026monitoring. Embeddings learned without labels flagged 83% of synthetic faults on three channels @duthe2024unsupervised], [Real faults at sea],
)

The ground, or a structure in it, is the subject of #n("geo_n") of the #n("included") studies (@tab:geo). They are tested more strictly than the others: #n("geo_strict") of the #n("geo_n") hold out recordings, events or sites, against #w("rest_strict") of the remaining 78. The stricter tests cluster in geophysics and on buried lines, though. None of the six studies on tunnels and track beds has one, and only one of the seven on wells and storage.

The band of the source is where knowledge of the ground can replace model size. It lies below 2 Hz for pressure in a well, between 0.2 and 0.5 Hz for the magnitude of a large earthquake, and at 40 to 70 Hz for rock that lands beside a highway. An engineer who knows the mechanism can name the band before the first recording is made, and can explain afterwards why the feature worked. Spatial context is knowledge of the same kind, because the length of cable that responds depends on the distance of the source and on how fast the ground damps the wave.

Amplitude needs more care. Alone it could not separate surface waves from noise @dumont2020deep, it barely beat guessing among windows that a trigger had picked @rahaman2026deep, it reached 64.0% balanced accuracy for earthquakes where the full set reached 77.2% @gkontzis2026hybrid, and it stayed 10 points below the energy of a single mode on a conveyor @liu2026full. It did carry weight as one input among several @yuan2024intrusion @rodriguez2025automatic.

One gap is our own. Soil, burial depth and coupling decide how much of a vibration reaches the glass, but we did not code them, so this review cannot say how often they are reported. The checklist and the benchmark outline below ask for them.

== A workflow for lightweight models

#fig("framework", wide: true, alt: "Flow chart with five steps and two decisions that lead to a feature model, a compact network or a Transformer")[A workflow for lightweight DAS models. The five steps on top fix the data and the features. The decisions below choose the smallest model that meets the target on held-out data. SVM: support vector machine. #drawn]

@fig:framework turns the findings into a procedure. The first two steps cost nothing and matter most: fix the band from the physics of the source, and split the data by recording, day or site before anything is computed. The third builds a baseline from band energies, envelope energy and a few neighboring channels. In the fourth, one conditional family is added at a time and stays only if the held-out score rises by more than its spread across folds. The fifth ranks what is left inside the training folds, with several methods, and keeps the features on which they agree.

Only then comes the model. If trees or an SVM meet the target on held-out data, the work is done. If they do not, the next candidate is a compact CNN on time–space windows, to be pruned or distilled for the device. A Transformer needs a reason: a large unlabeled archive, long-range context that matters, or a measured gain on new sites. Each step rests on evidence collected here, but the sequence as a whole is a proposal that we have not tested.

#tbl("lean", wide: true, place: top, [Twelve features to start from.],
  notes: [Family verdicts are those of @fig:scorecard. The source band comes from the physics of the target (@fig:bands). Code: `scripts/lean_features.py`.],
  (auto, 0.95fr, auto, 2.1fr, auto, 2.3fr), align: (right, left, left, left, left, left),
  [No.], [Feature], [Unit], [How it is computed], [Family verdict], [Used or supported by],
  [1], [Band energy], [dB], [Logarithm of the mean power in the source band], [Keep], [#by("ekechukwu2021well"), #by("sawi2026rapid")],
  [2], [Band share], [–], [Its share of the power in a fixed band, here 1–100 Hz], [Keep], [#by("li2024detection")],
  [3–5], [Three sub-band shares], [–], [Lower, middle and upper third of the band over its total], [Keep], [#by("wang2020multi"), #by("li2024detection")],
  [6], [Spectral centroid], [Hz], [Mean frequency in the source band, weighted by power], [Conditional], [#by("han2025abnormal"), #by("gkontzis2026hybrid")],
  [7], [Crest factor], [–], [Peak of the filtered signal over its RMS], [Conditional], [#by("han2025abnormal"), #by("gkontzis2026hybrid")],
  [8], [Duration], [s], [Time the envelope stays above half of its peak], [Conditional], [#by("yuan2024intrusion"), #by("yurekli2025real")],
  [9], [Footprint], [m], [Length of cable with at least half of the peak amplitude], [Keep], [#by("almukhametov2026argus"), #by("gkontzis2026hybrid")],
  [10], [Coherence], [–], [Mean peak correlation between channels 10 m apart], [Keep], [#by("dumont2020deep"), #by("gkontzis2026hybrid")],
  [11], [Moveout], [s/m], [Arrival time per meter; the sign gives the direction], [Keep], [#by("corera2023long"), #by("gkontzis2026hybrid")],
  [12], [Coincidence], [–], [Share of responding channels active at the same time], [Keep], [#by("almukhametov2026argus")],
)

For the third step, @tab:lean names twelve features to start from. They describe the two families that need no training, band energy and spatial context, and add three cheap values from conditional families that should be dropped if they do not help. Band energy is a level in decibels and still follows distance and coupling. The other eleven are in hertz, seconds and meters or carry no unit, and none uses the channel number, so they can be compared between interrogators. A reference implementation that needs only NumPy is part of the supplementary material.

We tested the units, not the accuracy. On 200 simulated signals of digging, vehicles, machines and noise, cutting the sampling rate to a quarter and doubling the channel spacing moved no value by more than 2% of its spread (median over signals). The test also caught a mistake that is easy to make: a band share taken over the whole recorded spectrum moved by more than half of its spread, because the total power depends on the sampling rate. The reference band has to be fixed in hertz as well. How well the twelve features separate real events has not been benchmarked.

== Research gaps and agenda

#tbl("gaps", wide: true, place: top, [Gaps found in this review and steps that would close them.],
  (1.15fr, 2.7fr, 3.1fr),
  [Gap], [What the review shows], [Next step],
  [Easy tests], [#n("level/Level 1: random or unspecified split") of #n("included") studies use a random or unspecified split], [Publish split files grouped by recording, and add a score for a site that was left out],
  [Few places], [#n("two_sets") studies share two public sets, each recorded at one place], [An open collection from several sites, with gauge length, sessions and event times],
  [Selection judged on familiar data], [One study compares subsets on unseen arrays @rodriguez2025automatic], [Repeat selection with days and sites held out, and report how stable the subset is],
  [Partial cost figures], [#n("both_reported") studies report both parameters and latency; four use field hardware], [Time the whole chain from raw data to alarm, extraction included],
  [Missing alarm rates], [#n("metrics/False or nuisance alarms") studies report false or nuisance alarms], [State alarms per kilometer and day on continuous recordings],
  [Thresholds that do not travel], [Ten of twelve networks still ranked events well at a second site, but only four still decided well @rahaman2026deep], [Report a score without a threshold beside the accuracy, and set the threshold on a few windows from the new site],
  [Large pre-trained models], [The two largest encoders have 28 and 97 million parameters @duan2025self @shi2026gait], [Distill them into networks that run beside the interrogator],
  [Unchecked explanations], [Four studies use SHAP, and none reports feedback from operators], [Measure stability, and test explanations with the people who answer the alarms],
  [Thinly covered fields], [Industrial machinery, structures, marine cables and wells have two to six studies each], [Few-shot learning, simulation and shared recordings],
  [Closed code], [#N("code") studies link to their code], [Release code and splits with the paper],
)

The answer to RQ4 is that the largest gap is not in the models (@tab:gaps). It is the test. Until recordings, days and sites are held out as a matter of routine, neither a new feature nor a new network can show what it is worth. The other gaps, in open data, cost, alarm rates and explanation, follow from it. @tab:checklist lists what a paper should report so that the next review can compare numbers instead of counting directions. Its last column shows the distance still to go: none of the items that we counted is met by more than #n("metrics/F1 score") of the #n("included") studies.

#tbl("checklist", wide: true, [Reporting checklist for feature-based and learned DAS models.],
  notes: [The last column counts the #n("included") studies that meet the item; for features and selection it counts among the #n("with_selection") that reduce their input. A dash marks items that we did not code.],
  (0.7fr, 3.4fr, 1.6fr),
  [Item], [What to state], [Met today],
  [Sensor], [Gauge length, channel spacing and pulse rate], [–],
  [Ground], [Soil or rock, burial depth, cable type and coupling], [–],
  [Data], [Recordings, days and sites; events and samples per class], [–],
  [Windows], [Length, overlap, and the recording each window comes from], [–],
  [Split], [The unit held out (recording, day or site) and the lists of files], [Unit held out: #n("heldout")],
  [Features], [Formula, band in hertz, and number before and after selection], [Both numbers: #n("cut_n") of #n("with_selection")],
  [Selection], [Method, the data it was fitted on, and agreement across folds or methods], [Agreement: 3 of #n("with_selection")],
  [Model], [Input size, parameters and training data], [Parameters: #n("params_reported")],
  [Score], [Balanced accuracy or macro-F1 with its spread, the confusion matrix, and a score without a threshold for new sites], [F1: #n("metrics/F1 score")],
  [Alarms], [False alarms per kilometer and day on continuous data, and precision at the share of events expected there], [False or nuisance alarms: #n("metrics/False or nuisance alarms")],
  [Cost], [Time for extraction and for inference, and the hardware used], [Latency: #n("latency_reported")],
  [Access], [Links to data, code and split], [Data: #n("avail/Public"), code: #n("code")],
)

== A benchmark for DAS in geo-disciplines <sec:benchmark>

#tbl("benchmark", wide: true, place: top, [Outline of a DAS benchmark for geo-disciplines.],
  (1.05fr, 3.3fr, 2.1fr),
  [Part], [What it should contain], [Finding behind it],
  [Sites in three dimensions], [At least three sites with the cable route, burial depth and source positions surveyed], [#n("two_sets") studies share two public sets, each recorded at one place],
  [Ground and cable], [Soil or rock profile, stiffness and water level; cable type, installation and coupling], [The useful band and the amplitude change with the site],
  [Recordings], [Raw continuous days with gauge length, channel spacing and pulse rate, and repeated events with time and position], [Windows cut from one recording are not independent],
  [Fixed splits], [File lists for another recording, another day and another site, with 10, 30 and 100 labeled events per class], [#n("pairs/Transfer to new data/worse") of #n("pairs/Transfer to new data/n") comparisons with new data show a loss],
  [Scores], [Macro-F1 for each split, false alarms per kilometer and day, and time from raw data to alarm on named hardware], [#n("metrics/False or nuisance alarms") studies report false alarms, #n("both_reported") both size and latency],
  [Baselines], [The twelve features of @tab:lean with gradient boosting, and a CNN below 100,000 parameters], [Small networks built for the task stayed within #pts("sizes/own/low") points of large ones, small baselines did not],
)

Most of these gaps would close with one good data set. #by("phoon2025benchmarking") asks where the benchmark tests of the geo-disciplines are, and #by("tang2027research") counted two papers in the collection of this journal, the first of them on footing design @cai2024geoai. Neither uses fiber sensing. The collection asks for a realistic configuration in three dimensions, representative ground, realistic training data, and metrics that show the value for a decision. @tab:benchmark translates them for DAS.

Research test sites are a natural place to begin. The same editorial proposes them as platforms for training and testing models, and their ground is documented already. A cable trenched through two or three such sites, with the same hammer, excavator and vehicle at known positions, would answer three questions that the two common sets cannot: how much a feature changes with the soil, which of the twelve features survive the move, and whether a Transformer earns its cost at a site it has never seen.

== Limitations of this review <sec:limits>

_Selection of papers._ Only open-access papers were eligible, which removed #n("closed") records before screening, and #n("not_retrieved") reports could not be retrieved. Both losses favor publishers with open journals, and the #n("publisher/MDPI") studies from MDPI reflect this. As a check we read what the index shows of 15 closed-access papers that select or reduce features, in most cases the abstract. Three give the number of features before and after, with cuts of 48, 65 and 84%, which lies within the range of the open papers. Abstracts cannot show how the models were tested. Web of Science, Scopus and IEEE Xplore were searched only in April 2026, the exact query used in IEEE Xplore was not kept, and work in other languages was left out.

_Coding._ The ratings, the quality scores and the data extraction were done by a language model under written rules, without an independent second reviewer. Single cells of the workbook may therefore be wrong. Some verdicts would survive such errors better than others: band energy would lose its place on the keep list after three recoded findings and spatial context after four, while a single one would lift the learned compact code onto it.

_Synthesis._ Counting directions ignores the size of effects, and comparisons taken from one paper are not independent. The medians mix points of accuracy with points of F1. Authors also tend to report what worked, so support is probably overstated for every family.

#named[_Our own work._ Two included studies have authors of this review. All four of us wrote #by("khan2026event"), and one of us is a co-author of #by("rahaman2026deep"). They supply][_Two influential studies._ Two included studies @khan2026event @rahaman2026deep supply] #n("influential/findings") of the #n("evidence_n") findings and #n("influential/pairs") of the #n("pairs_n") comparisons, among them all #n("pairs/Split protocol/n") on the split protocol and 15 of the #n("pairs/Transfer to new data/n") with new data. Without them two verdicts change: spectral descriptors would pass the bar for keeping, and the marks of location would be left with too few studies. The median loss on new data shrinks from #pts("pairs/Transfer to new data/median") to #pts("influential/median/Transfer to new data") points, and the median cost of feature selection from #pts("pairs/Feature selection/median") to #pts("influential/median/Feature selection") points, now from four comparisons.
