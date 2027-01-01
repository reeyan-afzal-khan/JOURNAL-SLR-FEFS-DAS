#import "../template.typ": *

= What to keep, test and discard (RQ3) <sec:keep>

The two previous sections described what studies do. This one weighs what they found. It draws on the #n("evidence_n") coded findings and #n("pairs_n") comparisons described in @sec:method.

== The evidence scorecard

@fig:scorecard shows the findings for and against each of the 17 feature families. Three families pass the bar for keeping, two should be discarded first, eight depend on the case, and four have too few studies for a verdict.

#fig("scorecard", wide: true, alt: "Diverging bars of findings against, neutral and in support for seventeen feature families, with verdicts")[Evidence scorecard. Each bar counts findings on one feature family. Keep: at least 70% in support. Discard first: at least half against, and more than in support. Families with fewer than three studies get no verdict.]

Counting findings has limits. It ignores effect size, it treats a careful ablation and a passing remark alike, and authors tend to report the features that worked. We therefore repeated the count without indirect evidence, that is, without results of a full pipeline, physical arguments, design choices, costs, component loadings and visual exploration. That left #n("direct_n") findings. The same three families stayed on the keep list and the same two on the discard list. One verdict moved: MFCC fell to discard first, so we treat it as unstable. The intervals are wide everywhere (@tab:intervals), and for the learned compact code five findings are not much to go on.

The bar for keeping a family is a choice too. Nothing changes when it is set at 75%. At 65% or less, time–frequency images would join the keep list, and at 80% spatial context would just miss it, with 11 of 14 findings in support. Band energy and the compact code stay on the list, and the two discarded families stay off it, wherever the bar is put between 60 and 80%.

#let score(k) = { let r = facts.score.at(k); [#r.supports / #r.neutral / #r.against] }
#let span(k) = { let r = facts.score.at(k); [#r.pct% (#r.interval.first()–#r.interval.last())] }
#let direct(k) = { let r = facts.direct.at(k); [#r.pct%] }
#tbl("intervals", [Support for the families with a clear or unstable verdict.],
  notes: [Findings are given as supporting / neutral / against, the share with its 95% Wilson interval. The last column leaves out indirect evidence.],
  (2.3fr, 1.15fr, 1.35fr, auto), align: (left, right, right, right),
  [Family], [Findings], [Share in support], [Direct only],
  ..(("Band energy in the source band", "Band energy in the source band"), ("Learned compact code", "Learned compact code"), ("Spatial and cross-channel context", "Spatial and cross-channel context"), ("Cepstral coefficients (MFCC)", "Cepstral coefficients (MFCC)"), ("Phase components", "Phase components"), ("Sub-bands outside the source band", "Sub-bands outside the source band")).map(p => ([#p.last()], score(p.first()), span(p.first()), direct(p.first()))).flatten(),
)

== Keep

_Band energy in the source band._ Ten of eleven findings support it. The reason is physical: a source shakes the ground in a band set by its mechanism, and the fiber responds there. @fig:bands collects the bands that studies found or chose for their target. Thirteen of the fifteen end at 100 Hz or below, and five at 10 Hz or below. The other two follow from their source as well: microseismic events in a geothermal well reached 150 Hz, and birds on a power line call between 500 and 4,000 Hz. The two common benchmarks are recorded at 8 to 20 kHz. For most targets a few hundred samples per second would do, which cuts storage and computing before any model is chosen.

#fig("bands", alt: "Horizontal bars on a logarithmic frequency axis for fifteen targets, thirteen of them at 100 hertz or below")[Frequency bands that carried the target. Bars that fade out have no lower limit. The shaded range, 4 to 10 kHz, is half the sampling rate of the two common benchmarks. The bands are starting points, because gauge length, soil and coupling shift them.]

_Spatial and cross-channel context._ Eleven of fourteen findings support it, and they come from five application areas. It is also what makes DAS different from a single sensor, so leaving it out wastes the instrument. The width should match the event. Eighteen channels on a plate, twenty beside a railway and seventeen on a campus were best in their studies @zahoor2023automated @xie2023label @jeong2026dygnn, and wider windows did worse. Part of the gain can be an artifact, though. On the BJTU benchmark, spatial descriptors named the recording date 38 points better than chance, more than any other domain did @khan2026event. The gain should be confirmed on recordings held out.

_A compact code trained for the task._ Where labels are few or the event has no known formula, a small encoder is worth its cost, on one condition: it has to be trained with the classifier or a contrastive goal. A code trained only to rebuild its input spends its capacity on noise, and was 10 points worse @kozmin2025semi.

== Test before keeping

Eight families helped in some studies and not in others. What decides is visible in most cases:

- _Amplitude and energy_ are a cheap baseline that belongs in every first model. They should never be the only input, because they follow distance and coupling as well as the event.
- _Time–frequency images_ pay when the spectrum changes during the event. For impacts and steady machines, a waveform image or a few band energies did as well.
- _Mode decomposition_ is useful when one mode isolates the fault, and only if the added latency is acceptable.
- _Wavelets_ earn their place through two or three sub-bands. The full set adds little.
- _MFCCs_ should be compared with plain band energies first, which cost less and usually match them. The clearest case for them is a source with a voice, such as birds on a power line @fan2026deep.
- _Shape factors and higher moments_ overlap heavily. One of kurtosis, crest factor or impulse factor is enough.
- _Spectral descriptors_ such as centroid and bandwidth can stand in for one another.
- _Other image encodings_ (Gramian fields, recurrence plots, Markov fields) reached high scores with large pretrained networks, but a network of 1,391 parameters on raw data did better on the same benchmark @yeke2026otdr @gao2026nanonet.

== Discard first

_Sub-bands outside the source band._ All seven findings speak against them. #by("kozmin2025intelligent") excluded the upper half of 64 wavelet channels at once and found the best among the lowest six. Two microseismic detectors worked on data thinned fourfold in time. One was right on 98.6% of its test samples @huot2022detection, the other on all 260 @yu2024daseventnet. #by("peng2020identifications") kept one sample in fifteen for gait recognition. This is also the cheapest saving, because it comes before any feature is computed.

_Phase components._ This verdict concerns the phase of a Fourier coefficient or of a cross-correlation, not the optical phase, which is the DAS measurement itself. With the magnitude of the STFT alone the error of a pre-trained model was 0.23%, with magnitude and phase 0.81% @duan2026cross. Phase cross-correlation took hours and changed nothing @rodriguez2025automatic, and dropping phase statistics cost less than 0.8 points @liu2025rapidb. Timing between channels still matters, but it is better captured by spatial features.

Fine resolution may be the next candidate, though only one study tested it. Images of 32 × 32 pixels with one bit per pixel separated four kinds of events as well as 128 × 128 pixels in gray (98.5 against 98.4%) @yu2025time. Whether that holds for events that look more alike is open.

One more input deserves a warning although only two studies speak to it. Channel number, location and other marks of the acquisition should not be model inputs. They invite the model to memorize where events happened, as the authors of a railway study that used them point out themselves @yurekli2025real. Even ordinary features carry such marks: every feature domain identified the recording date better than chance @khan2026event.

== What each design choice buys

#fig("comparisons", alt: "Strip plot of score changes for nine design choices")[Gain or loss from one design choice. Each dot is one comparison inside one study, signed so that right is better. Diamonds mark the median with one value per study, and bars its 95% interval where at least six studies exist. The column on the right counts gains. Pairs without a score in points are left out.]

@fig:comparisons ranks design choices by what they changed inside single studies. Choosing the band or mode brought the most (a median of #pts("pairs/Band or mode choice/median") points), followed by spatial context (#pts("pairs/Spatial context/median")), learned instead of handcrafted features (#pts("pairs/Handcrafted vs learned/median")) and feature fusion (#pts("pairs/Feature fusion/median")). Projection, model compression and the move to a Transformer sit at about zero. Selecting a subset cost #pts("pairs/Feature selection/median") points, and testing on data from elsewhere cost #pts("pairs/Transfer to new data/median").

#let kinds = (("Band or mode choice", [Band or mode chosen]), ("Spatial context", [Spatial context]), ("Handcrafted vs learned", [Learned features]), ("Feature fusion", [Fusion of features]), ("Model compression", [Smaller model]), ("Projection or compression", [Projection of inputs]), ("Transformer vs smaller model", [Transformer]), ("Feature selection", [Feature subset]), ("Transfer to new data", [New data]))
#tbl("choices", [Median change in points for each design choice.],
  notes: [Positive values mean a better score. The first median is over all pairs with a score in points, the second over one value per study. The interval is a 95% interval for the second median, taken from the ranks of the study values; it needs at least six studies.],
  (1.6fr, auto, auto, auto, auto, auto), align: (left, right, right, right, right, right),
  [Design choice], [Pairs], [Median], [Studies], [Median], [95% interval],
  ..kinds.map(((k, t)) => { let p = facts.pairs.at(k); let s = facts.by_study.at(k); (t, [#p.points], [#signed(p.median)], [#s.studies], [#signed(s.median)], if s.low == none [–] else [#signed(s.low) to #signed(s.high)]) }).flatten(),
)

Giving every study the same weight changes little (@tab:choices). The order of the design choices stays as it was, and for three of them the interval leaves out zero: spatial context and fusion on the side of gain, new data on the side of loss. The interval for learned features just reaches zero, because they scored lower in three of the fourteen studies. Band choice and subset selection rest on three studies each and projection on five, too few for an interval.

Two remarks keep the learned features in proportion. Many of the handcrafted baselines were weak: an SVM on a few statistics is easy to beat. And the ranking reversed when leakage was controlled. With whole sessions or time blocks held out, gradient boosting on 1,002 descriptors beat a CNN on the raw signal by 8.0 and 16.4 points @khan2026event. A study of bird calls, also with whole recordings held out, saw both outcomes: against a threshold on decomposed modes, an attention network gained 4.3 points and a recurrent one lost 0.7 @fan2026deep. Learned features win on familiar data. Whether they win on new data is open.

== Do larger models pay?

#fig("size", alt: "Scatter plot of test error against number of parameters on one benchmark")[Size and error on the BJTU benchmark. All models use the released split. Both axes are logarithmic, and the best models are at the top. Values come from four studies @benbrahim2026noise @gao2026nanonet @duan2025self @dione2026dastatformer. KAN: Kolmogorov–Arnold network.]

#tbl("small", wide: true, [Small models beside larger ones on the same data.],
  notes: [Parameter counts are in thousands (k) or millions (M). Scores are accuracy, or F1 where marked.],
  (auto, 2fr, 1.8fr, 1.5fr, auto, auto, auto), align: (left, left, left, left, right, right, right),
  [Study], [Small model], [Larger model], [Data], [Size ratio], [Small (%)], [Large (%)],
  [#by("gao2026nanonet")], [Searched CNN, 1.4 k], [Masked autoencoder, 28 M], [BJTU benchmark], [20,129], [99.68], [99.68],
  [#by("gao2026nanonet")], [Searched CNN, 1.2 k], [Masked autoencoder, 28 M], [Damage prevention, field], [22,876], [98.19], [95.00],
  [#by("xie2023label")], [One-layer autoencoder, 1.3 k], [Three-layer autoencoder, 315 k], [Railway perimeter], [235], [86.5 F1], [79.1 F1],
  [#by("luo2025real")], [Distilled CNN, 31 k], [ResNet-34, 8.2 M], [Second data set], [265], [95.39], [97.67],
  [#by("khan2026event")], [Graph network, 56 k], [Hybrid Transformer, 16 M], [Tomasov, blocked split], [288], [77.59], [78.83],
  [#by("benbrahim2026noise")], [Plain CNN, 73 k], [CNN with spline layers, 3.4 M], [BJTU benchmark], [46], [99.38], [99.87],
  [#by("ma2023yolox")], [Pruned YOLOX, 134 k], [YOLOX, 8.6 M], [Broken wires], [65], [100 F1], [100 F1],
  [#by("zhang2026lightweight")], [Distilled vision Transformer, 0.37 M], [Vision Transformer, 2.9 M], [Digging distance], [7.8], [87.96], [88.65],
  [#by("jiang2025vibration")], [CNN with GRU, 0.76 M], [Vision Transformer, 51 M], [Buried cable], [67], [99.64], [95.64],
  [#by("colares2025fiber")], [MobileNetV2, 2.4 M], [Vision Transformer, 86 M], [Vehicle counting], [36], [85.0], [87.0],
)

On the benchmark that most studies share, size and error are almost unrelated (@fig:size). A searched network of 1,391 parameters equals a pre-trained Transformer 20,000 times its size, and a plain CNN of 73,000 parameters comes within half a point of the best result. @tab:small shows the same pattern on other data. In ten pairs, the small model was better three times, equal twice and worse five times, never by more than 2.3 points.

This does not make large models useless. Pre-training pays when labels are scarce @duan2025self, and vehicle counting did gain from a Transformer. It means that the burden of proof lies with the larger model. The BJTU benchmark in particular is close to saturated. A difference of 0.1 points there corresponds to about three test samples, so it cannot tell two good models apart.

The answer to RQ3 in one sentence: keep the energy in the source band, the pattern across neighboring channels and, where labels are scarce, a small code trained for the task; test everything else against that baseline; and drop out-of-band content and phase components first.
