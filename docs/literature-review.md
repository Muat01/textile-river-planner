# Textile wastewater on the upper Citarum: what is known and what is missing

I found no published model that decides dyeing schedules, storage and shared treatment capacity together while the receiving river's flow is uncertain. Every pair of neighbouring pieces has been studied, some of them decades ago, so the opening is narrow. It rests on what these searches returned and is not proof that no such model exists.

The strongest local case turned out to be a real shared treatment plant south of Bandung that receives more wastewater than it was designed for. That changes the question from "when should factories dye?" to "should the plant be repaired, enlarged, protected by storage, or relieved by better schedules?"

## The local problem

### Textile load near Majalaya

A small tributary, the Cikakembang, carries more textile pollution than it can absorb. One study of a 2.36 km reach with 12 textile outfalls put its capacity at 199 kg of BOD and 1,104 kg of COD a day under the weakest river class, the one for irrigation ([Kent 2025](https://doi.org/10.22441/sinergi.2025.2.020) (not read in full)). A search excerpt of the same paper gives present loads of about 968 and 1,291 kg a day, which I could not confirm in the full text. A second study found that the river would still miss the class II limits even if every inlet met its wastewater standard ([Wiryawardhana 2026](https://doi.org/10.14710/jil.24.1.181-190)). Its industrial flows were set by trial and error, not measured, and its velocity errors reach 36%.

### Factories and households

Factories alone will not clean the main river. For the upper Citarum in July 2018, a low-flow month, households were estimated to supply 83.5% of the BOD load and industry 6.6%, or about 12,300 kg a day ([Djuwita 2021](https://doi.org/10.5614/j.eng.technol.sci.2021.53.1.12)). The estimate uses emission factors, covers BOD only, and contains totals that do not agree with each other. A field study of the Bandung basin instead named industry as the clearest source of deterioration for BOD, COD, temperature and salts ([van Ginkel 2015](https://essay.utwente.nl/68814/1/Ginkel-Kees-van.pdf) (not read in full)). The two can both hold if factories dominate some tributaries and households the basin. A project on factories should therefore measure untreated textile load and a local reach, and must not promise a clean Citarum.

### Dry-season flow

Low flow makes the same waste more harmful. BOD and COD are about twice as high in the dry season, and one tributary's flow fell by 85% between a wet and a dry day (van Ginkel 2015). At Nanjung, the upper basin's outlet, flow ranges from about 2.7 to 578 cubic metres a second ([Hidayat 2013](https://journal.ipb.ac.id/index.php/JIPI/article/download/8383/6531) (not read in full)). Gauge records at Majalaya are considered unreliable; only Nanjung was judged usable.

### The shared plant at Cisirung

A shared plant already exists, and it is overloaded on paper and worse in practice. It was designed for an average of 175 litres a second, while 24 factories sent about 207 in 2016 ([Adiana 2018](https://jurnalsda.pusair-pu.go.id/index.php/JSDA/article/view/313/371) (not read in full)). An ITB thesis reports that only about 69 litres a second, 6,000 of 17,851 cubic metres a day, were actually treated ([ITB record](https://digilib.itb.ac.id/gdl/view/31580/) (not read in full)). News reports differ widely on what it can handle: 15,000 cubic metres a day nominally, 5,000 to 8,000 in a 2018 inspection, and preparation for 8,000 in 2024. Its present state is unknown to me.

## Existing models

### Dyeing schedules

Better order sequences save water inside one factory. Grouping orders by colour and depth cut fresh water use by 18 to 21% in one plant ([Zhou 2017](https://doi.org/10.1016/j.jclepro.2016.09.047) (not read in full)) and by 20 to 30%, with about 20% less wastewater, in another ([Jiang 2010](https://doi.org/10.1016/j.jclepro.2010.07.004) (not read in full)). Pollution enters such models as a cost per machine cleaning, with no effluent limit, treatment plant or river ([Zhang 2017](https://doi.org/10.3390/su9101754)).

### Discharge coordination

Timing discharges to a plant's capacity is not new. Auctions have been used to share a treatment plant's flow and pollutant capacity among factories, reducing the impact of industrial discharges by up to 21% in simulation ([Murillo 2011](https://doi.org/10.1016/j.envsoft.2011.01.005) (not read in full)). A related formulation shifts discharges with retention tanks but treats plant capacity as fixed, leaves production untouched, and has no pollutants, river or uncertainty ([Bofill 2016](https://arxiv.org/abs/1609.05367)). Factory schedules have also been joined to the running of one plant's own treatment unit, with 10% less sludge ([Gouveia 2000](https://doi.org/10.1016/S1570-7946%2800%2980147-9) (not read in full)).

### River-based limits

Matching discharge to river flow has a long history. Treatment plants have been planned over several flow regimes since the 1980s ([Herbay 1983](https://doi.org/10.1029/WR019i006p01481) (not read in full)), seasonal limits can be set at equal yearly risk ([Rossman 1989](https://doi.org/10.1029/WR025i010p02083) (not read in full)), and one scheme schedules polluters on the river as jobs on a machine ([Mohan 2016](https://doi.org/10.1007/s40710-016-0121-y) (not read in full)). Two-stage stochastic programmes for load allocation under uncertain flow exist too ([Meng 2017](https://doi.org/10.3390/w9080573) (not read in full)). None of these, as far as their abstracts show, looks inside the factory.

### Shared capacity

Capacity planning for shared plants is a separate line. It covers long-term expansion of an industrial park's plant under uncertain growth ([Savun-Hekimoğlu 2023](https://doi.org/10.1016/j.scitotenv.2023.167223) (not read in full)) and allocation and pricing in an Indian textile cluster ([Shah 2021](https://doi.org/10.1007/978-981-33-6695-4_8) (not read in full)). The nearest competitor plans investment, discharge allocation and production activity together for a coal-chemical park ([Dai 2023](https://doi.org/10.1016/j.omega.2023.102914) (not read in full)). Its abstract mentions no schedules, storage or uncertain river flow, and it must be read in full before any claim of novelty.

| Study | Production schedule | Storage | Shared plant capacity as a choice | River | Uncertain flow |
|---|---|---|---|---|---|
| Zhang 2017 | yes | no | no | no | no |
| Bofill 2016 | fixed | yes | no | no | no |
| Murillo 2011 (abstract) | not stated | not stated | no | no | not stated |
| Mohan 2016 (abstract) | no | not stated | no | yes | not stated |
| Meng 2017 (abstract) | no | no | not stated | yes | yes |
| Savun-Hekimoğlu 2023 (abstract) | no | not stated | yes | not stated | growth, not flow |
| Dai 2023 (abstract) | activity level | not stated | yes | not stated | not stated |
| **This project** | yes | yes | yes | yes | yes |

## Research question

For a textile cluster served by one overloaded treatment plant, how should a fixed budget be split between restoring the plant, enlarging it, adding storage and changing dyeing schedules, so that the least untreated load reaches the river when its flow is low?

One simple check shapes the design. Moving a discharge in time cannot fix a plant whose average inflow exceeds its capacity; only less water or more capacity can. On the published figures, a cut of about 15% in wastewater would bring 207 litres a second down to the design value of 175. The savings reported for colour sequencing are of that size, although they refer to dyeing water in other factories. Against the 69 litres a second said to be treated in practice, schedules alone would not come close. The useful result may therefore be a threshold: how well the plant must work before scheduling matters.

## Data and its limits

Public sources give the plant's design flow, total inflow, number of factories, river class limits and rainfall. West Java publishes a table of yearly average discharge by gauge for 2023 and 2024, which is too coarse for daily flow. Still missing are flow and strength for each factory, hourly patterns, the plant's present capacity, dyeing orders, and the cost of repair and expansion. Orders and hourly patterns will have to be generated and labelled as assumed unless a site visit supplies them.

Coverage: Papers without a mark came to me as automatic summaries of their text, so check exact numbers before reuse; for Zhang 2017 the summary covered the model but not the detailed results. The PDFs of Kent 2025 and Adiana 2018 would not open. Conference papers and Indonesian theses were not searched systematically.
