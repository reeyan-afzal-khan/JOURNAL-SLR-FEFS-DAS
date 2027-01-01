#import "../template.typ": *

= Feature selection and dimensionality reduction (RQ2) <sec:selection>

Fewer than half of the studies (#n("with_selection") of #n("included")) report any step that removes inputs, shrinks the model or shows what it relies on. The habit follows the type of feature: 25 of the 36 handcrafted studies include such a step, but only 28 of the 83 learned ones. Even fewer measure what it does. Nineteen give the number of inputs before and after (@fig:reduction), and eleven compare the same model on both (@tab:reduced).

== Filter methods

A filter scores each feature without the classifier, by correlation, analysis of variance (ANOVA) or mutual information @guyon2003introduction @peng2005feature. #N("selection/Filter") studies use one. #by("han2025abnormal") combined ANOVA with Pearson correlation to cut 20 tunnel features to 15. #by("almukhametov2026argus") scored 67 trigger features by effect size and class overlap and passed four to a first filter and ten to a second. #by("kozmin2025intelligent") ranked 64 wavelet channels by peak signal-to-noise ratio and kept two. In a mode-based pipeline, weakly correlated modes were discarded before the network saw them @li2025optical. Which score is used seems to matter little. For a stacked ensemble on spectral bins, five ranking rules ended within 0.3 points of each other, and the better half of 2,048 bins did slightly better than all of them @liu2026calstack.

Filters are fast and independent of the model, which suits long DAS recordings. They judge features one at a time, though, so a pair that is useful only together can be lost, and copies survive unless a check for redundancy follows. They also inherit every fault of the labels. #by("rahman2024remote") ranked 22 features of a rail test loop, but had named two of the four classes from plots of the same kind of features. The filter then ranks the rule that made the labels.

== Wrapper methods

Wrappers search for a good subset by training the classifier again and again, as in recursive feature elimination (RFE) @guyon2002gene and Boruta @kursa2010feature. #N("selection/Wrapper") studies use them. #by("rodriguez2025automatic") applied RFE with gradient boosting to 105 descriptors of channel quality and kept 17. Theirs is the most telling result on selection in this review, because they also tested on arrays that were left out of training. Adding features kept raising the score on familiar arrays, but beyond a small set it lowered the score on unfamiliar ones. Six phase-correlation features that took two to four hours to compute gave no gain and were dropped.

#by("iribas2026physically") removed one spectral property at a time from a set of seven. No single removal cost more than 3.2 points, so each property can be replaced by the others. In a set of eleven statistics from one channel, the spectral width and the centroid were the costliest to remove @lin2025rapid. #by("gkontzis2026hybrid") removed whole blocks, and leaving out seven spatial descriptors cost 7.0 points of balanced accuracy. Wrappers answer the practical question directly, but they are slow, and their answer holds for one classifier on one data set.

== Embedded methods

Embedded methods read importance from the trained model, through split gain in tree ensembles @breiman2001random @chen2016xgboost, sparse weights, or SHapley Additive exPlanations (SHAP) values @lundberg2020local. #N("selection/Embedded") studies rely on them. #by("pan2022cable") kept the four autoregressive coefficients that a random forest used most, out of seven, and lost 0.7 to 1.0 points. #by("sawi2026rapid") went from 127 statistics to 56 by correlation, to six by SHAP, and to three after removing copies. Three of their top six features carried the same information, which exposes the known weakness of importance scores: correlated features share the credit, so a high rank does not prove that a feature is needed.

== Band, channel and mode choice

The simplest reduction is to decide which part of the signal to read. #N("selection/Band, channel or mode choice") studies choose a frequency band, a set of channels or one decomposed mode. No other reduction pays as reliably: choosing a band or a mode raised the score in #n("pairs/Band or mode choice/better") of #n("pairs/Band or mode choice/n") comparisons. Three selected bands gained 53.3 points over the broad band @shi2021recognition, the energy of one mode 10 points over broadband RMS @liu2026full, and one low band cut the error of a pressure estimate to a third @ekechukwu2021well. An excavator's distance from a pipeline was read from the first decomposed mode 2.8 and 3.9 points better than from the raw signal @zhang2026research. The one loss was 1.8 points, at a fence where the detector had to make do with three bands @pierau2025acoustic. Three bands picked from the known calls of fin whales were enough for a standard CNN at 95.9% @morellmonzo2026multispectral.

#fig("reduction", alt: "Dot plot of the number of inputs before and after reduction in nineteen studies")[How far inputs were cut. Number of input values before and after selection or reduction in the nineteen studies that report both. The median cut is #n("cut_median")%.]

Choosing positions along the fiber is harder. #by("tejedor2021multi") trained on the most active of 400 candidate positions. False alarms fell by eight points, but threat detection lost six. A better class score can hide a worse trade for the operator.

== Projection and learned bottlenecks

Projection replaces the inputs by a few combinations of them. #N("selection/Projection") studies do this, mostly by principal component analysis (PCA). Its effect on accuracy is neutral overall: of #n("pairs/Projection or compression/n") comparisons, #w("pairs/Projection or compression/better") improved, #w("pairs/Projection or compression/worse") got worse and one stayed the same. PCA took 31 rockfall parameters to 14 and gained two points @yuan2024intrusion, took 35 image descriptors to seven for 0.4 points @yang2023real, took 384 statistics to 59 for a small network that reached 98.6% @chen2023pattern, and cost one point on spectrograms while saving almost no test time @tee2025fiber. Shrinking an image follows the same logic until detail is lost: 32 × 32 pixels did as well as 128 × 128 for four kinds of events, and 16 × 16 cost seven points @yu2025time. Scalograms of conveyor rollers could shrink from 64 × 64 to 28 × 28 without loss, while 16 × 16 cost eleven @xia2026otdr. Even an audio codec made for speech and music serves as a projection. Recordings stored in a fiftieth of the space cost three classifiers 0.7 to 1.3 points @xu2025real. A projection still needs every original feature to be computed and mixes physical quantities, so it lightens the classifier but not the extraction, and it weakens interpretation. Partial least squares keeps the directions that relate to the target, which let #by("mishima2026monitoring") track the exposed length of submarine cables.

An autoencoder bottleneck is the learned counterpart (#w("selection/Learned bottleneck") studies). #by("kozmin2025semi") compressed 18,432 values to 288. Ten values from a stacked autoencoder told seven states of a pipe elbow apart within 2.2 points of a network that read all 8,400 spectral lines @peng2020distributed. #by("hu2024markov") found the code of an image more useful than either the raw series or the image itself. Small encoders suffice. In railway monitoring, one with 1,340 parameters beat a version 235 times larger @xie2023label.

#tbl("reduced", [The same model before and after its input was reduced.],
  notes: [KL transform: Karhunen–Loève transform, a form of PCA. Scores are accuracy, or macro-F1 where marked F1 and balanced accuracy where marked BA. Values from #by("yu2025time") were read off a figure. Where a study tested several models, the table shows one or two; the workbook has them all.],
  (1.5fr, 0.95fr, 1.45fr, 1.5fr, auto), align: (left, left, left, left, right),
  [Study and model], [Method], [Inputs], [Score (%)], [Change],
  [#by("pan2022cable"), random forest], [Embedded], [7 → 4], [98.67 → 97.67], [−1.0],
  [#by("yuan2024intrusion"), neural network], [PCA], [31 → 14], [73.6 → 75.6], [+2.0],
  [#by("yang2023real"), weighted SVM], [KL transform], [35 → 7], [98.7 → 98.3], [−0.4],
  [#by("liu2026calstack"), ensemble], [PCA], [1,024 → 128], [94.67 → 95.06], [+0.4],
  [#by("liu2025rapidb"), random forest], [VMD fit], [12,800 → 24], [99.24 → 97.40], [−1.8],
  [#by("liu2025rapidb"), SVM], [VMD fit], [12,800 → 24], [89.89 → 94.32], [+4.4],
  [#by("tee2025fiber"), SVM], [PCA], [not reported], [99.6 → 98.6], [−1.0],
  [#by("tee2025fiber"), nearest neighbor], [PCA], [not reported], [100 → 100], [0.0],
  [#by("yu2025time"), one-layer CNN], [Smaller image], [16,384 → 1,024], [98.65 → 98.50], [−0.2],
  [#by("yu2025time"), one-layer CNN], [Smaller image], [1,024 → 256], [98.50 → 91.25], [−7.3],
  [#by("xia2026otdr"), small CNN], [Smaller image], [4,096 → 784], [98.56 → 99.06 F1], [+0.5],
  [#by("xia2026otdr"), small CNN], [Smaller image], [4,096 → 256], [98.56 → 87.76 F1], [−10.8],
  [#by("xu2025real"), spiking network], [Audio codec], [50 times less data], [100 → 98.7], [−1.3],
  [#by("liu2026calstack"), ensemble], [ANOVA rank], [2,048 → 1,024], [94.23 → 94.67], [+0.4],
  [#by("iribas2026physically"), SVM], [Worst single removal], [7 → 6], [98.3 → 95.1 BA], [−3.2],
  [#by("khan2026event"), LightGBM], [Consensus of eight], [1,002 → 53], [98.90 → 93.08 F1], [−5.8],
  [#by("khan2026event"), LightGBM], [Consensus of eight], [1,002 → 52], [81.98 → 73.59 F1], [−8.4],
)

== Selection inside deep networks

A network can be reduced after training. #N("selection/Model compression") studies compress the model itself, by pruning weights, storing them with fewer bits, training a small network to imitate a large one @hinton2015distilling, or searching for a smaller design. The results are striking. Pruning 98.4% of the weights changed no detection of broken wires, though on video from only ten breaks @ma2023yolox. Weights rounded to powers of two ran on an FPGA without loss, as long as the first layer was spared @luo2023real. A student with 30,771 parameters came within 2.3 points of its teacher of 8.2 million on a second data set, where the same student trained without the teacher fell 12 points further @luo2025real. #by("zhang2026lightweight") distilled a vision Transformer to an eighth of its size for 0.7 points. #by("shi2022multi") let an attention layer decide which of its fused channels to drop, and keeping a third of them cut 132.5 million parameters to 56.7 million for 0.4 points. A network that is small already has less to give. The single layer of #by("yu2025time") lost 3.4 points when 40% of the weights in the layer behind it were removed, and 13 when half of them were.

#N("selection/Masking or token study") studies ask the network what it used, by hiding parts of the input and watching the error or by reading its inner weights. This is feature selection in all but name. With half of all patches hidden, a masked autoencoder kept its error at 0.32%. Hiding whole channels raised it to 1.50% and hiding whole time periods to 3.18% @duan2025self. Its successor tolerated 90% of patches hidden and did best on the magnitude of the STFT, without its phase @duan2026cross. The redundancy of DAS data is large, and it is not evenly spread: single patches can go at no cost, whole channels and periods cannot. Attention weights can rank inputs too, yet in one railway study a weighting layer added 0.2 points for 60% more parameters @jiang2026application. Activation maps show where a network looks. Those of a microseismic detector lay on the event even where tube waves crossed the same window @yu2024daseventnet, a sign that it had learned the event and not its surroundings.

== Trends across applications

#let short = (("Band, channel or mode choice", "band, channel or mode"), ("Model compression", "model compression"), ("Learned bottleneck", "learned bottleneck"), ("Masking or token study", "masking study"))
#let lowered(t) = { let hit = short.find(p => p.first() == t); if hit != none { hit.last() } else { lower(t) } }
#tbl("selectionapp", [Selection and reduction by application.],
  notes: [Steps that share the first place are all listed.],
  (1.7fr, auto, auto, 2.3fr), align: (left, right, right, left),
  [Application], [Studies], [With a step], [Most frequent step],
  ..facts.selection_by_app.map(r => (r.app, str(r.n), [#r.used (#r.pct%)], if r.top.len() > 3 [four kinds, one study each] else [#r.top.map(lowered).join(", ") (#r.count#if r.top.len() > 1 [ each])])).flatten(),
)

The kind of reduction depends on where the model has to run (@tab:selectionapp). Four of the seven studies that compress a network work on pipelines and cables, where alarms have to be raised in real time. Seismology ranks designed descriptors with filters, wrappers and embedded scores. Road traffic hardly selects at all (one study in ten), and perimeter security, the largest field, is below average too.

== Synthesis

#tbl("selection", wide: true, place: bottom, size: 7.2pt, [Selection and reduction families.],
  notes: [_n_ is the number of studies; six studies appear in more than one row.],
  (0.95fr, 1.5fr, 1.05fr, 1.4fr, 1.6fr, 2.0fr, auto), align: (left, left, left, left, left, left, right),
  [Family], [Representative methods], [What remains], [Main purpose], [Reported effect], [Examples], [_n_],
  [Filter], [ANOVA, correlation, mutual information, effect size], [Original features], [Remove copies and weak features before training], [Cuts of 25 to 97%], [#by("han2025abnormal"), #by("almukhametov2026argus"), #by("kozmin2025intelligent")], [#n("selection/Filter")],
  [Wrapper], [Recursive elimination, Boruta, removal of one feature or block], [Original features], [Best subset for one classifier], [105 → 17 with better scores on unseen arrays], [#by("rodriguez2025automatic"), #by("iribas2026physically"), #by("gkontzis2026hybrid")], [#n("selection/Wrapper")],
  [Embedded], [Split gain, sparse weights, SHAP], [Original features], [Rank features and explain the model], [7 → 4 for 0.7 to 1.0 points], [#by("pan2022cable"), #by("qin2025identification"), #by("sawi2026rapid")], [#n("selection/Embedded")],
  [Band, channel, mode], [Source band, active channels, one mode], [Part of the signal], [Cut the input before features are computed], [Gains in 13 of 14 comparisons, up to 53.3 points], [#by("shi2021recognition"), #by("pierau2025acoustic"), #by("xia2026otdr")], [#n("selection/Band, channel or mode choice")],
  [Projection], [PCA, partial least squares], [Mixtures of all features], [Decorrelate and shrink the classifier], [Median change −#pts("pairs/Projection or compression/median") points], [#by("chen2023pattern"), #by("yuan2024intrusion"), #by("mishima2026monitoring")], [#n("selection/Projection")],
  [Learned bottleneck], [Autoencoder code], [Learned code], [Compress with few or no labels], [18,432 → 288 and 8,400 → 10 values], [#by("kozmin2025semi"), #by("xie2023label"), #by("peng2020distributed")], [#n("selection/Learned bottleneck")],
  [Model compression], [Pruning, quantization, distillation, architecture search], [Fewer or shorter weights], [Run in real time beside the fiber], [−3.4 to 0 points for 40 to 99.6% fewer weights], [#by("ma2023yolox"), #by("luo2025real"), #by("zhang2026lightweight")], [#n("selection/Model compression")],
  [Masking study], [Hidden patches, SHAP over segments, attention weights, activation maps], [Evidence on what is used], [Explain the network], [Half of the patches hidden at 0.32% error], [#by("duan2025self"), #by("duan2026cross"), #by("han2025explainable")], [#n("selection/Masking or token study")],
)

@tab:selection puts the families of selection side by side. The answer to RQ2 is that selection buys size, speed and readability, not accuracy on familiar data. In #w("pairs/Feature selection/worse") of #w("pairs/Feature selection/n") comparisons of a feature subset with the full set, the subset lost, and the median cost was #pts("pairs/Feature selection/median") points (@tab:reduced). Two of the six come from #named[our own study][one study] @khan2026event, and without them the median cost is #pts("influential/median/Feature selection") points. Two findings qualify this. Reducing the signal before features are computed, through the choice of band or mode, did raise accuracy in all comparisons but one. And in the one study that tested unfamiliar arrays, the smaller set was the better one @rodriguez2025automatic. The five losses were measured on data from the same campaigns as the training set, where extra features can help by describing the recording rather than the event.

Two rules of good practice follow. Features should be ranked inside the training folds, because ranking them on all data lets the test set shape the model @ambroise2002selection. And one ranking is not enough. Feature selection is unstable on correlated data @kalousis2007stability @saeys2007review, and we found three studies that address this directly: #by("sawi2026rapid") averaged their models over 500 test sets, #by("liu2026calstack") kept the spectral bins that came up again and again in bootstrap samples, and #by("khan2026event") kept only features on which eight methods agreed.
