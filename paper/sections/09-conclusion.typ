#import "../template.typ": *

= Conclusion <sec:conclusion>

This review asked which features DAS models need and which can be thrown away. From #n("identified") records, #n("included") open-access studies in ten application areas were coded, almost half of them on questions about the ground or structures in it, together with #n("evidence_n") findings on feature families and #n("pairs_n") comparisons made inside single studies.

Three families earn their place. The energy in the band of the source describes what kind of event it was, the pattern across neighboring channels describes where it is and how it moves, and a compact code trained for the task fills in where labels are scarce. Two inputs can go first: sub-bands outside the source band, and the phase of spectral coefficients. Everything between, from MFCCs to wavelets and time–frequency images, helps in some tasks and should prove itself on held-out data before it is kept.

Size matters less than the direction of the field suggests. Learned features now drive most studies, and they do beat designed ones on familiar data. But small networks stayed within 2.3 points of models up to about 23,000 times larger, and in seven of ten pairs the larger model gained less than a point or nothing. Selecting features keeps most of the accuracy with a fraction of the inputs, and choosing the band before computing anything improves it.

The weak spot is the evidence. Three of four studies test their model on data drawn from the same recordings, and every comparison with new data shows a loss. Future work should start there: hold out recordings, days and sites; build an open collection from several places; time the whole chain from fiber to alarm; count false alarms per kilometer and day; and distill large pre-trained encoders into networks that run beside the interrogator. A benchmark at research test sites with documented ground would bring most of this together. With tests like these, the scorecard and the twelve starting features given here can be confirmed, corrected or overturned. The workbook is open for that purpose.
