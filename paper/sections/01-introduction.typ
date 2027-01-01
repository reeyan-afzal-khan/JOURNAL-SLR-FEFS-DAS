#import "../template.typ": *

= Introduction <sec:intro>

Distributed acoustic sensing (DAS) turns an optical fiber into a line of vibration sensors. An interrogator sends laser pulses into the fiber, measures the phase of the light scattered back by the glass, and converts changes in that phase into strain at points a few meters apart @hartog2017introduction @he2021optical. One unit can listen to tens of kilometers of cable, much of it already in the ground along pipelines, roads, railways and seabeds @lindsey2021fiber @zhan2020distributed. For the geo-disciplines this is an unusual source of data: the same kind of cable has recorded earthquakes, fluid injected into a well, rock falling beside a road and excavators working above a pipeline. Early fiber intrusion sensors only had to report that something had moved @juarez2005distributed. Operators now expect to be told what it was, where it happened and whether it matters.

That expectation has turned DAS into a machine learning problem. A single experiment can produce 170 GB of ambient noise to search @dumont2020deep or 215 days of continuous recordings to pick @corsaro2026transformer, far more than an analyst can inspect. Between the fiber and the classifier sits a step that many papers mention only in passing: deciding which numbers should describe the signal. Feature extraction turns raw traces into such numbers, for example the energy in a frequency band, the shape of a wavelet, or the activations of a neural network. Feature selection and dimensionality reduction then remove what the model does not need.

The first step has changed quickly. The classical chain computed band energies or shape descriptors and passed them to a Gaussian mixture or a support vector machine (SVM) @tejedor2016toward @sun2015recognition. Convolutional networks moved the extraction inside the model @shiloh2019efficient. Attention @vaswani2017attention, vision Transformers @dosovitskiy2021image and masked pre-training @he2022masked followed. In the sample reviewed here, #n("attention") studies use a Transformer or self-supervised pre-training, and #n("attention_recent") of them appeared in 2025 or 2026. The largest of these networks has 97 million parameters @shi2026gait.

Size has a price. When a vision Transformer and MobileNetV2 counted vehicles on the same data, the Transformer gained two points of accuracy for 36 times the parameters and seven times the latency @colares2025fiber. Interpretation suffers as well. Attention weights are a weak guide to what a network relies on @jain2019attention, and for decisions with consequences a readable model is safer than an explanation added afterwards @rudin2019stop. An operator who sends a crew to a remote valve wants to know why the alarm was raised, and the model often has to run on a small computer beside the interrogator. #by("phoon2024trustworthy") asks that trustworthiness be made an explicit goal of machine learning in geotechnics, and notes that such systems count as high-risk under the European AI Act because they may guard critical infrastructure.

Work in neighboring fields suggests that the choice of inputs deserves more attention than the size of the model. A survey of soil images traces the same path from designed texture and color descriptors to deep networks @boulos2026soil. For piles in soft soil, inputs that carry the interaction of soil and pile predicted the base resistance better than properties of the soil and the pile alone @nguyen2025influence. And when soil compaction was judged by the sound of the roller, fixed wavelet features with 666 trained parameters reached 89.3% at a site left out of training, against 87.2% for a convolutional network with 54,467 @edjah2026audio.

Large models are worth their cost only if they find something that simpler features miss. This review therefore asks which features DAS models actually need and which can be thrown away. The question matters beyond accuracy. A feature that can be dropped need not be computed, stored or explained, and if a few physical quantities carry most of the information, a light and readable model will do. Four research questions (RQs) guide the work:

- *RQ1.* Which types of feature extraction are used most in DAS event classification, and how do they relate to the temporal, spectral and spatiotemporal character of the signal?
- *RQ2.* How are feature selection and dimensionality reduction applied to improve accuracy, efficiency and interpretability?
- *RQ3.* Which feature families are worth keeping across applications, and which can be discarded first?
- *RQ4.* What gaps remain in robustness, transferability and real-time deployment?

#fig("pipeline", wide: true, alt: "Four panels: sensing, feature extraction, selection, and learning")[From fiber to decision. This review covers steps 2 and 3. The signals are simulated for illustration, and the groups in step 3 are the verdicts derived in @sec:keep. CNN: convolutional neural network; MFCC: mel-frequency cepstral coefficients; STFT: short-time Fourier transform. #drawn]

#ind The paper makes six contributions:

+ a review of #n("included") open-access studies from 2020 to 2026 in ten application areas, #n("geo_n") of them on questions about the ground or structures in it. It is reported under the 2020 edition of the Preferred Reporting Items for Systematic Reviews and Meta-Analyses (PRISMA), with every screening decision, code and quality score in an open Excel workbook;
+ a synthesis of extraction methods by signal domain and of selection methods by mechanism;
+ an evidence scorecard, built from #n("evidence_n") coded findings, that sorts 17 feature families into keep, conditional, discard first and too few studies;
+ a set of #n("pairs_n") before-and-after comparisons taken inside single studies, which shows what band choice, spatial context, fusion, selection, compression and new test data each do to the score, with a list of #n("sizes/networks") networks whose size and score are both stated;
+ a set of twelve starting features in hertz and meters, released as code, and a five-step workflow for lightweight DAS models;
+ a reporting checklist and the outline of a DAS benchmark for geo-disciplines.

#ind @fig:pipeline shows the chain from fiber to decision. @sec:related compares this review with earlier ones, and @sec:method gives the protocol. @sec:landscape maps the field. @sec:extraction, @sec:selection and @sec:keep answer RQ1 to RQ3 in turn, @sec:discussion takes up RQ4 with the limits of the evidence, and @sec:conclusion concludes.
