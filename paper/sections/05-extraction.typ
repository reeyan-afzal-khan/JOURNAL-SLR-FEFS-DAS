#import "../template.typ": *

= Feature extraction (RQ1) <sec:extraction>

Most studies let a network find its features. Of the #n("included"), #n("ftype/Learned") rely on learned features, #n("ftype/Handcrafted") on handcrafted ones, and #n("ftype/Hybrid") combine the two (@fig:sunburst). The history is not a simple march toward deep learning, though: handcrafted pipelines still make up #n("ftype_year/2026/Handcrafted") of the #n("years/2026") studies from 2026. @fig:taxonomy lists the families by what they describe, and @fig:evidence-map shows where each one is used. A study can count in several families.

#fig("sunburst", alt: "Two-ring chart of feature type and main model family")[Feature type and main model. The inner ring shows how the features are made, the outer ring the model that reads them. Numbers are studies.]

#fig("taxonomy", wide: true, alt: "Two panels of horizontal bars listing extraction families and selection families")[Map of methods. (a) Families of feature extraction by the domain they describe. (b) Families of selection and reduction. Bars count studies and are split by feature type; a study can appear in several rows. One further study uses entropy.]

#fig("evidence-map", alt: "Bubble matrix of feature domains against application areas")[Where each family is used. Numbers are studies per feature domain and application area.]

== Handcrafted features

A handcrafted feature is a formula chosen before training. Its meaning is known, its cost is known, and it can be checked against the physics of the source.

=== Time domain
Time-domain descriptors summarize the waveform of one channel: energy, root mean square (RMS), peaks, envelope, zero crossings, and moments such as skewness and kurtosis. They cost almost nothing to compute and are the most common designed input (#n("domain/Time") studies).

They can carry a classifier a long way. #by("zhang2026pipeline") separated leaks, hammering, pipe strikes and noise with short-time energy, zero-crossing rate and kurtosis compressed to six values, and reported 98.71% accuracy. #by("corera2023long") sorted vehicles into seven classes with four quantities chosen on physical grounds: amplitude follows weight, and the sign of the velocity gives the direction. In DAStatFormer, time statistics alone reached 99.1% on the BJTU benchmark, and all 24 attributes together 99.48% @dione2026dastatformer.

Two weaknesses recur. Many descriptors are copies of each other. #by("han2025abnormal") dropped variance, standard deviation, shape factor, kurtosis and clearance factor as redundant and kept 15 of 20 features. And amplitude depends on the distance to the source, the coupling of the cable and the gauge length @dean2017effect, so absolute energy describes the site as much as the event. None of the four features that #by("almukhametov2026argus") kept for their first microseismic filter was an amplitude. Higher moments are weak on their own: variance, skewness and kurtosis of decomposed modes stayed below 80% for three digging tools in strong noise @abufana2020variational.

=== Frequency domain and cepstrum
Spectral features describe how energy is spread over frequency, as the power spectral density (PSD), as summary values such as the centroid, or as the energy in a band. With $X(f)$ the discrete spectrum of one window, the energy in band $b$ and its share of the total are
$ E_b = sum_(f in b) |X(f)|^2, quad r_b = E_b / (sum_f |X(f)|^2). $ <eq:band>
The share $r_b$ removes the overall amplitude, which makes it less sensitive to distance and coupling than the raw energy.

#N("domain/Frequency") studies use spectral features, and in these the choice of band matters more than the choice of transform. #by("shi2021recognition") mapped three bands, split at 118 and 177 Hz by simulated annealing, to the color channels of an image and raised accuracy from 33.57 to 86.82%. #by("ekechukwu2021well") cut the error of a downhole pressure estimate from 14.2 to 4.7 psi by using only the band below 2 Hz. #by("li2024detection") replaced a general feature set by band-power ratios tied to the defect and gained 8.4 points. Little is lost by coarse bands: in few-shot recognition of machines, four band energies reached 98.80% and the full spectrum 98.85% @luong2023shot. One study disagrees. For events at telecom manholes, spectral density beat filter-bank energy by 1.9 to 11.3 points, depending on the classifier @zhirnov2023fiber.

Mel-frequency cepstral coefficients (MFCCs) come from speech recognition @davis1980comparison. They bend the frequency axis to match human hearing, which has no physical meaning for a digging bucket or a train. The #w("domain/Cepstral") studies with cepstral inputs give a mixed picture. #by("liu2025rapid") fed 20 MFCCs to a liquid network with 56 neurons and classified conveyor vibrations without error, on a random split of one site. #by("tomasov2025advancing") found them 0.14 points better than a redundant discrete Fourier transform, at the highest computing cost of the three inputs they tried. In railway intrusion detection MFCC was the worst of four transforms @zeng2024stnet, and when overlapping events had to be separated, speech-derived bands fell 2.3 points behind uniform ones @lin2026lightweight.

=== Time–frequency, wavelets and mode decomposition
Digging, footsteps and passing vehicles change within a second, and a single spectrum blurs that change. The short-time Fourier transform (STFT) keeps it, the S-transform and synchrosqueezing sharpen it, and #n("domain/Time-frequency") studies use one of them, nearly always as an image for a network. Sharper maps can help: replacing the STFT by a synchrosqueezed map gained 1.8 to 5.9 points in three networks @yao2023vibration. The image is not always needed, however. A plain picture of the waveform beat the time–frequency image by five points in fence monitoring and ran faster @zhang2022optical, and a time–space patch beat it by 2.4 points for construction machines @ge2022high.

Wavelets trade resolution in time against resolution in frequency @mallat1989theory. Among the #n("domain/Wavelet") studies that use them, the gain sits in a few sub-bands. #by("kozmin2025intelligent") ranked 64 wavelet-packet channels and found that two low-frequency ones supported 98.03% accuracy. Where whole wavelet sets were compared with plain spectra they lost, by 7.0 points against a redundant discrete Fourier transform @tomasov2025advancing and by 0.3 to 13.4 points against spectral density @zhirnov2023fiber.

Empirical mode decomposition (EMD) @huang1998empirical and variational mode decomposition (VMD) @dragomiretskiy2014variational let the data define the components. #N("domain/Mode decomposition") studies follow this route. Energy ratios of EMD modes gave 95.90% on five disturbance events @wang2020multi. The energy of one VMD mode beat broadband RMS by 10 points in idler diagnosis @liu2026full. Peak, center and width of each mode gave 24 numbers that replaced 12,800 samples, with changes between −1.8 and +4.4 points across six classifiers @liu2025rapidb. The weak side is transfer and cost. The EMD features that scored 95.9% on intrusion data fell to 26% when five vehicles had to be told apart, close to the 20% of a blind guess @chiang2023distributed, and the decomposition is the slowest step of an otherwise light pipeline @liu2025rapidb.

=== Spatial and spatiotemporal features
A fiber samples the wavefield every few meters, so an event leaves a footprint on several channels at once. Spatial descriptors measure that footprint: how energy decays along the fiber, how coherent neighboring channels are, how the arrival moves. #N("domain/Spatial") studies compute such descriptors, and #n("domain/Spatiotemporal image") pass the whole time–distance window to the model as an image.

No other domain shows gains this consistent. Removing 61 spatial descriptors from a set of 1,002 cost 5.1 points of macro-F1 on one public data set and 19.7 on another, and the 61 alone were stronger than 739 time–frequency descriptors @khan2026event. Weighting each point by its neighbors added 8.4 to 14.6 points near a metro tunnel @han2025abnormal. Seven spatial descriptors were worth 7.0 points of balanced accuracy for earthquakes @gkontzis2026hybrid. #by("wu2020vertical") turned the spread of band energy along the fiber into an estimate of how far away someone is digging. The footprint also travels: with the covariance between channels a model kept 94.21% accuracy on another site, and without it 68.19% @han2025explainable.

More channels are not always better. Accuracy on a plate rose from 83.60% with one channel to 91.20% with eighteen and fell to 90% with twenty-six @zahoor2023automated. A label-free railway detector was best with twenty channels and lost 29 points of F1 at thirty-five @xie2023label. The useful width is that of the event's footprint. A second caution concerns fixed positions. When the same place always produces the same event, a model can learn the place instead @khan2026event.

== Learned features

Learned features come out of training. They need no formula, but they need data, and their meaning has to be inferred afterwards.

=== Convolutional encoders
#N("model/CNN") studies use a convolutional neural network (CNN) as the main model, reading the signal as a trace, as a time–distance window or as a time–frequency image. Inputs that keep the fiber axis hold up best. The time–space patch of #by("ge2022high") reached 99.90% and lost only 0.7 points a week later, while their other inputs lost 2.0 to 2.6. On raw traces, a residual network with long kernels beat gradient boosting on 33 designed features by 5.5 points in track inspection @he2023defect. Detection networks from computer vision find and name events in one pass at 23 to 85 frames per second @xu2022real @zhang2022optical @zhang2024distributed.

Depth is rarely the limit. A shallow network behind a few simple filters beat deep pretrained networks by seven points when footsteps had to be told from false alarms @barantsov2023multichannel. A plain CNN with 73,000 parameters reached 99.38% on the BJTU benchmark, half a point behind a network of 3.36 million @benbrahim2026noise, and architecture search went down to 1,391 parameters without loss @gao2026nanonet. Transfer from natural images works if the network is fine-tuned, which gained about three points over frozen features @yeke2026otdr.

=== Recurrent networks
Eight studies place long short-term memory (LSTM), gated recurrent units (GRU) or a related cell after or instead of the convolution, to follow how an event unfolds @zheng2022deep @li2025event @li2025optical. Recurrence helps when several targets overlap. A sequence decoder reached 99.33% recall where simpler heads raised false alarms from fewer than 10 to more than 17 @yang2023phase. The length of the window matters as much as the cell. In earthquake recognition, going from 5 to 10 s gained 4.9 points, and nothing was gained beyond 15 s @zhan2024with.

=== Attention and Transformers
Attention relates distant samples or channels directly. #N("model/Transformer") studies build on a Transformer, and its gains over smaller models are uneven. It won 9.8 points when MFCC, Fourier and wavelet features were stacked, an input on which the CNN got worse @dione2025intrusion. It won two points in vehicle counting for 36 times the parameters @colares2025fiber. On buried-cable events it lost four points to a network 67 times smaller @jiang2025vibration, and in phase picking a full Transformer backbone fell nine points behind a U-Net, while one small Transformer block inside the same U-Net gained three @corsaro2026transformer. Attention seems to pay as a component more often than as a backbone.

=== Self-supervised, generative and graph models
Fields that lack labels do not lack recordings. Self-supervised models (#w("model/Self-supervised") studies) hide or alter part of the input and learn to restore or match it. With 90 labeled samples, the masked autoencoder of #by("duan2025self") cut the error from 16.5 to 10.0%. Contrastive training reached 92.2% without labels against 82.0% for manual features @zhang2025contrastive. Autoencoders and generative models (#n("model/Autoencoder or generative")) suit sites where only normal data exist. #by("almudevar2022unsupervised") detected roadworks with an area under the curve of 99.99 near the interrogator, but 74.9 at the far end of the fiber, where the signal is weak. A code is only as good as the goal it was trained for. When #by("kozmin2025semi") trained a 288-value code for reconstruction alone it gave 86.95%, and 97.01% when the classifier was trained with it. Graph networks (#n("model/Graph network")) treat channels as nodes, and removing the graph cost 16.6 points in anomaly detection @jeong2025spatiotemporal.

== Hybrid features

#N("ftype/Hybrid") studies give a model designed and learned features together, usually with a gain. Forty-three descriptors added 8.1 points to a raw-signal network @qin2025identification. Statistics added 2.7 points to learned features, because statistics separated the quiet background best and learned features the impacts @qiao2026disturbance. Joining domains helped in #n("pairs/Feature fusion/better") of #n("pairs/Feature fusion/n") comparisons, with a median gain of #pts("pairs/Feature fusion/median") points. The exception is instructive: stacking three feature sets lowered a CNN from 85.61 to 83.74% @dione2025intrusion. More input is not more information when the model is small and the sets overlap.

== Synthesis

#tbl("extraction", wide: true, size: 7.2pt, [Feature extraction families.],
  notes: [_n_ is the number of studies; a study can appear in several of the first eight rows and once in the last six, which count the main model.],
  (1.0fr, 1.55fr, 0.85fr, 1.25fr, 1.75fr, 2.05fr, auto), align: (left, left, left, left, left, left, right),
  [Family], [Representative methods], [Describes], [Main applications], [Weak point for DAS], [Examples], [_n_],
  [Time statistics], [Energy, RMS, peak and impulse factor, kurtosis, zero-crossing rate], [Temporal], [Pipelines, perimeters, structures], [Many are redundant; amplitude depends on distance and coupling], [#by("zhang2026pipeline"), #by("corera2023long"), #by("han2025abnormal")], [#n("domain/Time")],
  [Spectrum], [PSD, band energy and ratios, centroid], [Spectral], [Pipelines, perimeters, structures], [The band has to fit the source], [#by("shi2021recognition"), #by("ekechukwu2021well"), #by("li2024detection")], [#n("domain/Frequency")],
  [Cepstrum], [MFCC, log-mel bands], [Spectral], [Pipelines, perimeters], [Frequency axis made for hearing], [#by("liu2025rapid"), #by("tomasov2025advancing"), #by("sun2026physics")], [#n("domain/Cepstral")],
  [Time–frequency map], [STFT, S-transform, synchrosqueezing], [Spectral over time], [Pipelines, benchmarks], [Large input; window length to tune], [#by("yao2023vibration"), #by("zeng2024stnet"), #by("jeong2026dygnn")], [#n("domain/Time-frequency")],
  [Wavelets], [Packet energy, discrete and continuous transform], [Spectral over time], [Pipelines, perimeters, benchmarks], [Only a few sub-bands carry the gain], [#by("kozmin2025intelligent"), #by("sawi2026rapid"), #by("zhang2025contrastive")], [#n("domain/Wavelet")],
  [Mode decomposition], [EMD, VMD, feature mode decomposition], [Spectral over time], [Perimeters, machinery], [Slow; does not carry over to other tasks], [#by("wang2020multi"), #by("liu2025rapidb"), #by("liu2026full")], [#n("domain/Mode decomposition")],
  [Spatial descriptors], [Neighbor weighting, coherence, covariance, moveout], [Spatial], [Benchmarks, seismology, traffic], [Can learn the place instead of the event], [#by("khan2026event"), #by("han2025explainable"), #by("wu2020vertical")], [#n("domain/Spatial")],
  [Spatiotemporal image], [Time–distance window], [Spatiotemporal], [Pipelines, perimeters, seismology], [Changes with gauge length and channel spacing], [#by("ge2022high"), #by("dumont2020deep"), #by("xu2022real")], [#n("domain/Spatiotemporal image")],
  [CNN], [1-D and 2-D networks, residual networks, YOLO], [Local patterns], [All], [Needs labels; often larger than necessary], [#by("he2023defect"), #by("zhu2023seismic"), #by("gao2026nanonet")], [#n("model/CNN")],
  [Transformer], [Vision and signal Transformers], [Long-range links], [Pipelines, perimeters, traffic], [Size and latency; uneven gain], [#by("colares2025fiber"), #by("corsaro2026transformer"), #by("huang2025power")], [#n("model/Transformer")],
  [Recurrent], [LSTM, GRU, liquid network, often behind a CNN], [Order in time], [Varied], [Sequential, so harder to parallelize], [#by("zheng2022deep"), #by("li2025event"), #by("wang2026topology")], [8],
  [Self-supervised], [Masked autoencoder, contrastive learning], [What the pretext task needs], [Benchmarks, perimeters, marine], [Heavy pre-training], [#by("duan2025self"), #by("duthe2024unsupervised"), #by("shi2026gait")], [#n("model/Self-supervised")],
  [Autoencoder, generative], [Convolutional autoencoder, diffusion], [Normal behavior], [Perimeters, pipelines, railways], [Fails where the signal is weak], [#by("almudevar2022unsupervised"), #by("hu2024markov"), #by("zhu2025controllable")], [#n("model/Autoencoder or generative")],
  [Graph network], [Graph convolution and attention], [Links between channels], [Perimeters], [Neighborhood size to tune], [#by("jeong2025spatiotemporal"), #by("jeong2026dygnn")], [#n("model/Graph network")],
)

@tab:extraction sums up the families. The answer to RQ1 has three parts. Learned features are used most (#n("ftype/Learned") studies, or #n("ftype_pct/Learned")%), and convolution remains the workhorse behind them. The domains that studies draw on most are temporal (#n("domain/Time")), spatiotemporal (#n("domain/Spatiotemporal image")) and spectral (#n("domain/Frequency")). And each domain answers a different question about the event. Energy tells that something happened, the spectrum tells what kind of source it was, and the pattern across channels tells where it is and whether it moves. The three views complement each other, which is why joining them helped in most comparisons.
