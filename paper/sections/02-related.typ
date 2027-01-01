#import "../template.typ": *

= Related literature <sec:related>

Reviews of DAS fall into three groups. The first explains the instrument. #by("masoudi2016contributed") covered distributed measurement of dynamic strain, #by("he2021optical") reviewed principles and system designs, and #by("liu2022advances") followed progress in phase-sensitive optical time-domain reflectometry (φ-OTDR), the technique behind most DAS units. Their subject is the measurement, not the model that reads it.

The second group follows one application. #by("lindsey2021fiber"), #by("gorshkov2022scientific") and #by("rashid2025research") cover seismology and other earth science. #by("shahabudin2025systematic") analyzed 149 subsurface studies published from 2014 to 2025, #by("deng2025distributed") reviewed road traffic, and #by("tejedor2017machine") covered pipeline surveillance. In the subsurface work, convolutional networks dominate, and our count across ten areas agrees. A single field cannot show, however, whether a feature that works for microseismic events also works for an excavator.

The third group is about recognition itself and comes closest to this paper. #by("li2021pattern") organized pattern recognition for distributed vibration sensing by feature, model structure and performance. #by("kandamali2022machine") compared classical and deep classifiers of φ-OTDR events and stressed nuisance alarms. #by("venketeswaran2022recent") took in all kinds of fiber sensor, and #by("shao2025artificial") followed artificial intelligence through the DAS chain from augmentation to recognition. #by("zhu2023comprehensive") mapped the publications themselves, while #by("markom2025systematic") reviewed advances, applications and challenges.

Three questions stay open after these works, and they set the scope of this one. As far as their abstracts show, none treats feature selection or dimensionality reduction as a question of its own. None collects the evidence for and against individual feature families across applications. And the strength of that evidence, above all whether a model was tested on recordings it had never seen, has not been coded study by study. @tab:reviews sets the scope of each review beside ours.

#tbl("reviews", wide: true, [Earlier reviews and what this one adds.],
  notes: [Entries for earlier reviews are based on their titles and abstracts.],
  (1.62fr, 1.0fr, 1.1fr, 2.7fr, 2.4fr),
  [Review], [Field], [Type], [Main subject], [Added here],
  [#by("tejedor2017machine")], [Pipelines], [Narrative], [Recognition systems for pipeline surveillance and the problems of field use], [Nine more application areas; deep models],
  [#by("he2021optical")], [General], [Narrative], [Principles, types of reflectometer and applications], [Features and models],
  [#by("li2021pattern")], [General], [Narrative], [Features, model structures and recognition performance], [Studies up to 2026; evidence for each feature family],
  [#by("kandamali2022machine")], [General], [Narrative], [Classical and deep event classifiers, accuracy and nuisance alarms], [Selection and reduction; test protocol of every study],
  [#by("venketeswaran2022recent")], [All fiber sensors], [Narrative], [Machine learning across types of fiber sensor], [Features specific to DAS],
  [#by("gorshkov2022scientific")], [Science], [Narrative], [Scientific uses of DAS], [Engineering uses; features and models],
  [#by("zhu2023comprehensive")], [Distributed fiber sensing], [Bibliometric], [Publication map of signal processing and pattern recognition], [Content of the studies, not only their metadata],
  [#by("shahabudin2025systematic")], [Subsurface], [Systematic, 149 studies], [Processing methods and deep learning for subsurface data], [Applications above ground; selection and reduction],
  [#by("deng2025distributed")], [Road traffic], [Narrative], [Principles, signal processing and emerging uses], [Evidence that holds across applications],
  [#by("markom2025systematic")], [General], [Systematic], [Advances, applications and challenges], [Synthesis at the level of features],
  [#by("rashid2025research")], [Seismology], [Narrative], [Fiber design, deployment and seismic applications], [Features and models beyond seismology],
  [#by("shao2025artificial")], [General], [Narrative], [Artificial intelligence from augmentation and preprocessing to recognition], [Evidence on which inputs can be dropped],
  [*This review*], [*Ten applications*], [*Systematic, #n("included") studies*], [*Feature extraction and feature selection for DAS models, 2020 to 2026*], [*Scorecard of 17 feature families; #n("pairs_n") within-study comparisons*],
)
