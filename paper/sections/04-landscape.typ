#import "../template.typ": *

= Research landscape <sec:landscape>

This section describes the #n("included") included studies as a body of work: when they appeared, what they are about, who wrote them and which data they share.

#fig("landscape", wide: true, alt: "Bar charts of studies per year, per application and per country")[The included studies. (a) Studies per year by feature type; the search for 2026 ended on December 27. (b) Application areas. (c) Country or territory of the first author.]

== Publication trends and focus areas

Output grew from #n("years/2020") studies in 2020 to #n("years/2026") in 2026, and more than half of the sample appeared in the last two years (@fig:landscape). The dip in 2024 should not be read as fading interest. Only open-access papers were eligible, so the yearly counts also reflect where authors chose to publish.

Two applications make up almost half of the work: perimeter security with human activity (#n("app/Perimeter and human activity") studies) and pipelines and cables (#n("app/Pipelines and cables")). Both ask the same question, whether somebody is digging, walking or driving where they should not. Another #n("app/General event benchmarks") studies use public or laboratory event sets without a single application in mind. Seismology follows with #w("app/Seismology"), railways with #w("app/Railway") and road traffic with #w("app/Road traffic"). Industrial machinery, structures, marine cables and wells have two to six studies each, so conclusions for those fields rest on thin ground.

Sorted by question and not by industry, #n("geo_n") of the #n("included") studies ask something of the ground or of a structure in it. Buried pipelines and cables come first (#n("geo/Buried pipelines and cables/n")), then earthquakes and other geophysical signals (#w("geo/Geophysics/n")), wells and storage sites (#w("geo/Wells and storage/n")), belt conveyors (#w("geo/Mining and bulk handling/n")) and rockfall (#w("geo/Rockfall/n")). Tunnels, the track bed and marine cables have three each. @sec:geo returns to these groups.

The choice of features differs between fields. Learned features lead for pipelines, perimeters and benchmarks. All five studies on structures and tunnels and three of the six on industrial machinery use handcrafted ones. Data are scarce there, with as few as 205 samples in one study @brusamarello2024multilayer, and small samples favor designed descriptors. Supervised learning is the norm throughout (#n("label/Supervised") studies); #w("label/Semi- or self-supervised") use semi- or self-supervised training and #w("label/Unsupervised") work without labels.

== Global distribution

First authors come from #facts.country.len() countries and territories. China leads with #n("country/China") studies, ahead of the United States (#n("country/United States")), Spain (#n("country/Spain")), Türkiye (#n("country/Türkiye")), Russia (#n("country/Russia")), Malaysia (#n("country/Malaysia")) and Brazil (#n("country/Brazil")). When every affiliation is counted, #n("any_country/China") studies involve an institution in mainland China. Collaboration across borders is less common than these figures suggest: #n("multi_country") papers list affiliations from more than one country.

The concentration matters for transfer. Soil, cable type, traffic and construction machines differ between regions, and only #n("level/Level 3: new day, site, array or data set") studies test their model on another day, site, array or data set (@sec:discussion).

== Institutions, authors and venues

#tbl("leaders", [Leading venues, institutions and authors.],
  notes: [Venues and institutions with three or more studies and authors with four or more; fifteen further authors have three each. Institutions are those of the first author. Author names are matched as printed, so a common name may stand for more than one person.],
  (3.6fr, 1.6fr, auto), align: (left, left, right),
  [Name], [Publisher or country], [Studies],
  [_Sensors_], [MDPI], [#n("venue/Sensors")],
  [_Optics Express_], [Optica], [#n("venue/Optics Express")],
  [_IEEE Access_], [IEEE], [#n("venue/IEEE Access")],
  [_Scientific Reports_], [Springer Nature], [#n("venue/Scientific Reports")],
  [_Applied Sciences_], [MDPI], [#n("venue/Applied Sciences")],
  [_Electronics_], [MDPI], [#n("venue/Electronics")],
  [_Journal of Physics: Conference Series_], [IOP], [#n("venue/Journal of Physics: Conference Series")],
  [_Optical Fiber Technology_], [Elsevier], [#n("venue/Optical Fiber Technology")],
  [_Photonics_], [MDPI], [#n("venue/Photonics")],
  [Beijing Jiaotong University], [China], [#n("institution/Beijing Jiaotong University")],
  [Shanghai Jiao Tong University], [China], [#n("institution/Shanghai Jiao Tong University")],
  [Shantou University; Sichuan University; Southern University of Science and Technology; University of Science and Technology Beijing; Wuhan National Laboratory for Optoelectronics; Yanshan University], [China], [3 each],
  [Yi Shi], [China], [#n("authors/Shi, Yi")],
  [Zuyuan He; Ming Tang], [China], [4 each],
)

@tab:leaders lists the names that occur most often. Four groups stand out for sustained work. Shanghai Jiao Tong University moved from self-supervised pre-training @duan2025self @duan2026cross to networks with fewer than 2,000 parameters @gao2026nanonet. The Wuhan National Laboratory for Optoelectronics followed one line from a time–space network @ge2022high through quantization @luo2023real to a distilled model on a field-programmable gate array (FPGA) @luo2025real. Beijing Jiaotong University (BJTU) studied intrusion, track defects and tunnel vibration @wang2020multi @he2023defect @han2025abnormal and released the data set that others use most @cao2023open. Shantou University went from the choice of frequency bands @shi2021recognition to fused representations @shi2022multi and on to events for which no training data exist @shi2024event.

_Sensors_ alone published #n("venue/Sensors") of the #n("included") studies, and MDPI journals together #n("publisher/MDPI"). Elsevier follows with #n("publisher/Elsevier") and IEEE with #n("publisher/IEEE"). The open-access rule shapes this ranking, because subscription papers in optics and IEEE journals never entered the screening.

== Public data sets

#tbl("datasets", [Main public data sets used by the included studies.],
  notes: [Studies is the number of included papers that use the set.],
  (1.75fr, 2.3fr, 1.6fr, auto), align: (left, left, left, right),
  [Data set], [Content], [Size], [Studies],
  [BJTU φ-OTDR, #by("cao2023open")], [Six staged events on 5 and 10 km laboratory links], [15,612 samples of 10,000 × 12 values], [#n("bjtu")],
  [#by("tomasov2025comprehensive")], [Nine events around a buried campus fiber], [16 recordings, 1,700 channels, 20 kHz], [#n("tomasov")],
  [#by("huang2025power")], [Intrusion near a 40 to 80 km power cable], [8,571 samples], [1],
  [#by("luo2025real")], [Hammer, air pick and excavator], [10,249 and 875 samples], [1],
  [#by("lin2026lightweight")], [Six single events for mixing overlapping sources], [1,223 recordings], [1],
  [DAS1K, used by #by("sun2026physics")], [Ten third-party events near a pipeline], [4,008 samples], [1],
  [#by("rodriguez2025automatic")], [Channel quality on four offshore arrays], [About 50,000 channels], [1],
  [#by("corsaro2026transformer")], [Earthquakes at two volcanic sites], [200 training and 100 test events], [1],
  [DAShip, used by #by("huang2026direction")], [Ships passing over a submarine cable, with class and heading], [31,321 samples of four ship classes], [1],
  [Utah FORGE, used by #by("yu2024daseventnet")], [Microseismic events while a geothermal well was stimulated], [Seven days, 1,021 channels, 4 kHz], [2],
  [Cape EGS, used by #by("rahaman2026deep")], [Microseismic events from a well stimulated nearby], [3,974 labeled windows], [1],
)

Data can be downloaded for #n("avail/Public") studies. Another #n("avail/On request") offer it on request, #w("avail/Not available") state that it cannot be shared, and #n("avail/Not stated") say nothing. Two public sets have become the common yardstick (@tab:datasets). The BJTU set is used by #n("bjtu") studies and the campus set of #by("tomasov2025comprehensive") by #n("tomasov"). They make results comparable, but both were recorded at one place, and @sec:discussion shows how much the score depends on the way they are split. For earth science, PubDAS collects larger open recordings @spica2023pubdas.
