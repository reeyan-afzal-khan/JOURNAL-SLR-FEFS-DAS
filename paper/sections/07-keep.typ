#import "../template.typ": *

= What to keep, test and discard (RQ3) <sec:keep>

The two previous sections described what studies do. This one weighs what they found. It draws on the #n("evidence_n") coded findings and #n("pairs_n") comparisons described in @sec:method.

== The evidence scorecard

@fig:scorecard shows the findings for and against each of the 17 feature families. Two families pass the bar for keeping, three should be discarded first, ten depend on the case, and two have too few studies for a verdict.

#fig("scorecard", wide: true, alt: "Diverging bars of findings against, neutral and in support for seventeen feature families, with verdicts")[Evidence scorecard. Each bar counts findings on one feature family. Keep: at least 70% in support. Discard first: at least half against, and more than in support. Families with fewer than three studies get no verdict.]

Counting findings has limits. It ignores effect size, it treats a careful ablation and a passing remark alike, and authors tend to report the features that worked. We therefore repeated the count without indirect evidence, that is, without results of a full pipeline, physical arguments, design choices, costs, component loadings and visual exploration. That left #n("direct_n") findings. Both families stayed on the keep list. Three verdicts moved. The learned compact code joined the keep list, with six of seven direct findings in its favor, while entropy and the marks of location were left with too few studies for a verdict. The intervals are wide everywhere (@tab:intervals).

The bar for keeping a family is a choice too. Nothing changes when it is set at 75 or 80%. At 65% or less, four families would join the keep list, all with two thirds of their findings in support: the learned compact code, spectral descriptors, time–frequency images and entropy. Band energy and spatial context stay on the list, and the three discarded families stay off it, wherever the bar is put between 60 and 80%.

#let score(k) = { let r = facts.score.at(k); [#r.supports / #r.neutral / #r.against] }
#let span(k) = { let r = facts.score.at(k); [#r.pct% (#r.interval.first()–#r.interval.last())] }
#let direct(k) = { let r = facts.direct.at(k); [#r.pct%] }
#tbl("intervals", [Support for the families with a clear or unstable verdict.],
  notes: [Findings are given as supporting / neutral / against, the share with its 95% Wilson interval. The last column leaves out indirect evidence.],
  (2.3fr, 1.15fr, 1.35fr, auto), align: (left, right, right, right),
  [Family], [Findings], [Share in support], [Direct only],
  ..(("Band energy in the source band", "Band energy in the source band"), ("Spatial and cross-channel context", "Spatial and cross-channel context"), ("Learned compact code", "Learned compact code"), ("Phase components", "Phase components"), ("Sub-bands outside the source band", "Sub-bands outside the source band"), ("Location and acquisition identity", "Location and marks of the acquisition")).map(p => ([#p.last()], score(p.first()), span(p.first()), direct(p.first()))).flatten(),
)

== Keep

_Band energy in the source band._ Eleven of twelve findings support it. The reason is physical: a source shakes the ground in a band set by its mechanism, and the fiber responds there. @fig:bands collects the bands that studies found or chose for their target. Sixteen of the 22 end at 100 Hz or below, and six at 10 Hz or below. The other six have sources that ring higher, such as a conveyor roller (600 to 1,200 Hz), a hammer on an iron pipe (up to 2,000 Hz) or birds on a power line (500 to 4,000 Hz). A list of bands does not travel, though: when a detector chose its own, a fence and a buried cable ended up with different ones @pierau2025acoustic. The two common benchmarks are recorded at 8 to 20 kHz. For most targets a few hundred samples per second would do, which cuts storage and computing before any model is chosen.

_Spatial and cross-channel context._ Seventeen of twenty findings support it, and they come from six application areas. It is also what makes DAS different from a single sensor, so leaving it out wastes the instrument. The width should match the event. Eighteen channels on a plate, twenty beside a railway and seventeen on a campus were best in their studies @zahoor2023automated @xie2023label @jeong2026dygnn, and wider windows did worse. Part of the gain can be an artifact, though. On the BJTU benchmark, spatial descriptors named the recording date 38 points better than chance, more than any other domain did @khan2026event. The gain should be confirmed on recordings held out.

== Test before keeping

Ten families helped in some studies and not in others. What decides is visible in most cases:

- _A compact learned code_ misses the bar by one finding. It pays where labels are few or the event has no known formula, as in the gain from 71.9 to 96.60% with 90 labels @zeng2026learning. Rebuilding its input is not goal enough, however. Such a code spends its capacity on noise, and was 10 points worse than one trained together with the classifier @kozmin2025semi.
- _Amplitude and energy_ are a cheap baseline that belongs in every first model. They should never be the only input, because they follow distance and coupling as well as the event.
- _Time–frequency images_ pay when the spectrum changes during the event. For impacts and steady machines, a waveform image or a few band energies did about as well.
- _Mode decomposition_ is useful when one mode isolates the fault, and only if the added latency is acceptable.
- _Wavelets_ earn their place through two or three sub-bands or as a layer inside a network @lv2026high. A full set of them adds little.
- _MFCCs_ should be compared with plain band energies first, which cost less and often match them. The clearest case for them is a source with a voice, such as birds on a power line @fan2026deep.
- _Shape factors and higher moments_ overlap heavily. One of kurtosis, crest factor or impulse factor is enough, and kurtosis is the first to try.
- _Spectral descriptors_ such as centroid and bandwidth can stand in for one another, so one or two will do.
- _Entropy_ has only three findings to its name. As a rule for choosing a decomposed mode it picked one that scored 5.2 points below the choice of kurtosis @xia2026otdr.
- _Other image encodings_ (Gramian fields, recurrence plots, Markov fields) reached high scores with large pretrained networks, but a network of 1,391 parameters on raw data did better on the same benchmark @yeke2026otdr @gao2026nanonet.

== Discard first

_Sub-bands outside the source band._ Ten of eleven findings speak against them and none in their favor. #by("kozmin2025intelligent") excluded the upper half of 64 wavelet channels at once and found the best among the lowest six. Two microseismic detectors worked on data thinned fourfold in time. One was right on 98.6% of its test samples @huot2022detection, the other on all 260 @yu2024daseventnet. #by("peng2020identifications") kept one sample in fifteen for gait recognition. This is also the cheapest saving, because it comes before any feature is computed.

#fig("bands", alt: "Horizontal bars on a logarithmic frequency axis for twenty-two targets, sixteen of them at 100 hertz or below")[Frequency bands that carried the target. Bars that fade out have no lower limit. The shaded range, 4 to 10 kHz, is half the sampling rate of the two common benchmarks. The bands are starting points, because gauge length, soil and coupling shift them.]

_Phase components._ This verdict concerns the phase of a Fourier coefficient or of a cross-correlation, not the optical phase, which is the DAS measurement itself. With the magnitude of the STFT alone the error of a pre-trained model was 0.23%, with magnitude and phase 0.81% @duan2026cross. Phase cross-correlation took hours and changed nothing @rodriguez2025automatic, and dropping phase statistics cost less than 0.8 points @liu2025rapidb. One study disagrees: images of how the phase changes over time added 4.2 points to MFCC images on the BJTU benchmark @kamanga2024enhancing. With two of four findings against, this is the weakest of the three verdicts. Timing between channels still matters, but it is better captured by spatial features.

_Location and marks of the acquisition._ Channel number, position, date and type of cable should not be model inputs. Only three findings speak to this, all of them against. Such inputs invite the model to memorize where events happened, as the authors of a railway study that used them point out themselves @yurekli2025real. In another railway study, a flag for buried or fence cable went into the classifier although the event classes differ by cable @yang2023real. Even ordinary features carry such marks: every feature domain identified the recording date better than chance @khan2026event.

Fine resolution may be the next candidate, though only two studies tested it. Images of 32 × 32 pixels with one bit per pixel separated four kinds of events as well as 128 × 128 pixels in gray (98.5 against 98.4%) @yu2025time, and scalograms of conveyor rollers lost nothing at 28 × 28 @xia2026otdr. At 16 × 16 both lost, by seven and eleven points. Whether the same size does for events that look more alike is open.

== What each design choice buys

#fig("comparisons", alt: "Strip plot of score changes for nine design choices")[Gain or loss from one design choice. Each dot is one comparison inside one study, signed so that right is better. Diamonds mark the median with one value per study, and bars its 95% interval where at least six studies exist. The column on the right counts gains. Pairs without a score in points are left out.]

@fig:comparisons ranks design choices by what they changed inside single studies. Choosing the band or mode brought the most (a median of #pts("pairs/Band or mode choice/median") points), followed by learned instead of handcrafted features (#pts("pairs/Handcrafted vs learned/median")), spatial context (#pts("pairs/Spatial context/median")) and feature fusion (#pts("pairs/Feature fusion/median")). Projection, model compression and the move to a Transformer sit at about zero. Selecting a subset cost #pts("pairs/Feature selection/median") points, and testing on data from elsewhere cost #pts("pairs/Transfer to new data/median").

#let kinds = (("Band or mode choice", [Band or mode chosen]), ("Handcrafted vs learned", [Learned features]), ("Spatial context", [Spatial context]), ("Feature fusion", [Fusion of features]), ("Model compression", [Smaller model]), ("Projection or compression", [Projection of inputs]), ("Transformer vs smaller model", [Transformer]), ("Feature selection", [Feature subset]), ("Transfer to new data", [New data]))
#tbl("choices", [Median change in points for each design choice.],
  notes: [Positive values mean a better score. The first median is over all pairs with a score in points, the second over one value per study. The interval is a 95% interval for the second median, taken from the ranks of the study values; it needs at least six studies.],
  (1.6fr, auto, auto, auto, auto, auto), align: (left, right, right, right, right, right),
  [Design choice], [Pairs], [Median], [Studies], [Median], [95% interval],
  ..kinds.map(((k, t)) => { let p = facts.pairs.at(k); let s = facts.by_study.at(k); (t, [#p.points], [#signed(p.median)], [#s.studies], [#signed(s.median)], if s.low == none [–] else [#signed(s.low) to #signed(s.high)]) }).flatten(),
)

Giving every study the same weight changes little (@tab:choices). Band choice and learned features swap places at the top, and for five of the nine choices the interval leaves out zero: band choice, learned features, spatial context and fusion on the side of gain, new data on the side of loss. Learned features still scored lower in four of the 18 studies. Subset selection rests on four studies, too few for an interval.

Two remarks keep the learned features in proportion. Many of the handcrafted baselines were weak: an SVM on a few statistics is easy to beat. And the ranking reversed when leakage was controlled. With whole sessions or time blocks held out, gradient boosting on 1,002 descriptors beat a CNN on the raw signal by 8.0 and 16.4 points @khan2026event. The strength of the baseline decides as much as the split, though: on recordings of the same benchmark split by time, a wavelet CNN beat an SVM on time statistics by 16.5 points @lv2026high. A study of bird calls, also with whole recordings held out, saw both outcomes: against a threshold on decomposed modes, an attention network gained 4.3 points and a recurrent one lost 0.7 @fan2026deep. Learned features win on familiar data. Whether they win on new data is open.

== Do larger models pay?

#fig("size", alt: "Scatter plot of test error against number of parameters on one benchmark")[Size and error on the BJTU benchmark. All models use the released split. Both axes are logarithmic, and the best models are at the top. Values come from five studies @benbrahim2026noise @gao2026nanonet @duan2025self @dione2026dastatformer @wang2026stfmambaformer. KAN: Kolmogorov–Arnold network.]

#let weight(x, unit) = {
  if unit == "MB" { [#fmt(x)~MB] } else if x >= 1e7 { [#fmt(calc.round(x / 1e6))~M] } else if x >= 1e6 { [#fmt(calc.round(x / 1e6, digits: 1))~M] } else if x >= 1e4 { [#fmt(calc.round(x / 1e3))~k] } else { [#fmt(calc.round(x / 1e3, digits: 1))~k] }
}
#let mark(metric) = if metric == "Accuracy" [] else [~#metric]
#tbl("small", wide: true, [Small networks beside networks at least five times their size.],
  notes: [One pair per experiment: of all pairs that differ at least fivefold in size, the one with the highest mean score. Proposed: the network that the study put forward as its own. Sizes are parameters in thousands (k) or millions (M), or megabytes (MB). Scores are accuracy unless marked; mIoU: mean intersection over union. All scores of #by("han2025explainable") but one were read off a figure.],
  (1.5fr, auto, 2.5fr, 2.3fr, 1.75fr, auto, auto, auto, auto), align: (left, left, left, left, left, right, right, right, right),
  [Study], [Proposed], [Small network], [Larger network], [Data], [Size ratio], [Small (%)], [Large (%)], [Change],
  ..facts.sizes.pairs.map(r => ([#by(r.key)], if r.own [small] else if r.rival [large] else [neither], [#r.small, #weight(r.small_size, r.unit)], [#r.large, #weight(r.large_size, r.unit)], [#r.data],
    [#fmt(if r.ratio >= 10 { calc.round(r.ratio) } else { r.ratio })], [#fmt(r.small_score)#mark(r.metric)], [#fmt(r.large_score)#mark(r.metric)], [#signed(r.gain)])).flatten(),
)

On the benchmark that most studies share, size and error are almost unrelated (@fig:size). A searched network of 1,391 parameters equals a pre-trained Transformer 20,000 times its size, and a plain CNN of 73,000 parameters comes within half a point of the best result.

@tab:small widens the view to every experiment that states the size and score of networks at least five times apart: #n("sizes/all/n") pairs from #n("sizes/all/studies") studies. The small network was better in #n("sizes/all/better"), equal in #w("sizes/all/same") and worse in #n("sizes/all/worse"), and the median difference is #pts("sizes/all/median") points in favor of the larger one. On average, then, size buys very little.

The average hides a split. Where the small network was the study's own design, searched, pruned, distilled, pre-trained or fed a well-chosen transform, it won or tied #n("sizes/own/held") of #n("sizes/own/n") pairs and never lost by more than #pts("sizes/own/low") points. Where it only served as a baseline, it lost #n("sizes/other/worse") of #n("sizes/other/n"), by a median of #pts("sizes/other/median") points and once by #n("sizes/other/worst"), in a task where both networks failed (36 and 50% for vehicle speed). Authors tend to tune their own design with more care than a rival, and a proposal that loses is seldom published. The #w("sizes/neither/n") pairs from studies that proposed neither network are the fairest test, and there the larger one won #w("sizes/neither/worse") times, by a median of #pts("sizes/neither/median") points. A small network is enough when it is built for the task. It is no free replacement when it is not.

Large models keep their place where labels are scarce and recordings are plentiful, because pre-training pays there @duan2025self. Elsewhere the burden of proof lies with the larger model, and the BJTU benchmark cannot carry that proof any more. It is close to saturated: a difference of 0.1 points corresponds to about three test samples, so it cannot tell two good models apart.

The answer to RQ3 in one sentence: keep the energy in the source band and the pattern across neighboring channels; test everything else against that baseline, with a small learned code as the first candidate where labels are scarce; and drop out-of-band content first, then phase components and marks of the location.
