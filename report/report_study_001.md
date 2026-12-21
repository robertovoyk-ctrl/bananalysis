# Study #001: Banana Opening Methods

**Author:** Bubo. **Software:** Bananalysis Engine 1.0. **Type:** technical report on a numerical simulation.

## Abstract

Four ways of opening a banana were compared: from the stem end, from the flower end (the "monkey method"), by twisting, and with a knife slit. Published sources were reviewed first. No controlled comparison of the four methods was found in them. A mass-spring model of one ripe banana was then built on the geometry of a generated 3D model, and each method was run 6 times with randomised material strength. Four quantities were recorded per run: the force needed to open the peel, the peak indentation of the pulp, the number of peel fractures, and the share of the peel that released from the pulp. Because the material properties of banana tissue had to be assumed, the comparison was repeated on 100,000 virtual bananas in which every assumed property was drawn at random between half and double its baseline. Ranked on opening force, pulp indentation and peel fractures, the flower end placed first on 56% of them; the stem end placed first on 29%, the knife slit on 15% and the twist on none. All numbers in this report are simulation results obtained with assumed material parameters. No real bananas were tested.

## 1. What the sources say

Every statement below carries its source. Statements marked **unverified** appear in popular articles without a measurement or a citable study behind them.

### 1.1 Anatomy

- The banana fruit is botanically a berry, described as a "leathery berry". It has a protective outer layer (the peel) with numerous long, thin strings running lengthwise between the peel and the edible flesh. [S1]
- The strings are vascular tissue, commonly called phloem bundles. They carry nutrients along the growing fruit. They are edible; a Dole Nutrition Institute researcher is quoted saying there is no evidence they are harmful. [S2] [S3]
- The stalk end connects the fruit to the bunch. The opposite end is the blossom end, where remnants of the flower remain. [S1] [S4]
- The inner part of the common yellow dessert banana can be split lengthwise into three sections, which correspond to the three carpels. [S1]
- The peel is described as having three parts held together by seams, and pinching the flower tip is said to split it along them. [S4] **Unverified**: this is a brand blog, not a study.

### 1.2 What ripening does to the peel and pulp (measured)

- In a ripening study with a 2 mm probe (n = 9 fruit per day, 10 days at 26 to 30 °C), pulp firmness fell from 38.04 N on day 0 to 14.00 N on day 10. Peel firmness fell by 16% and peel toughness by 9.66% over the same period. [S5]
- Studies of "finger drop", where ripe bananas break off at the stem end, place the failure at the junction of the pedicel and the pulp and attribute it to weakening of the peel there, not to a true abscission zone. Higher pectin breakdown was measured at the rupture zone in a cultivar that drops easily. [S6]
- A second study links finger drop to a local fall in peel thickness and breaking load at the pedicel end during ripening. [S7]
- Lignin in the peel rises during ripening from 7% to 15% of dry matter. [S8]

### 1.3 Claims about the opening methods

- Stem end. A riper banana has a more flexible stem, while a less ripe stem "will snap more readily". [S4] **Unverified** (brand blog). Opening from the stem is said to often end in a "squishy mess". [S9] **Unverified** (brand blog).
- Flower end. Pinching the tip is said to split the peel into clean sections and to leave the strings on the peel. [S8] [S9] **Unverified**: the Wikipedia section making this claim is flagged as having no citations, and the fruit company gives no measurement.
- Twist and snap. A fruit company describes both. Of the twist it says it "can't guarantee this method will leave you with a perfect banana". [S4] **Unverified**.
- Knife. The same company suggests scoring the peel lightly with a knife. [S4] **Unverified**: no comparison with the other methods is given.
- No source in this review reports a measured comparison of force, bruising or cleanliness between the methods.

### 1.4 What primates do

- A primate dietary ecologist, Katharine Milton of UC Berkeley, is quoted calling the wild monkey and banana connection a "total fabrication": wild monkeys do not meet bananas unless they are around human habitation. [S10]
- One wildlife publication reports that primates given a banana start at the end opposite the stem and nibble it off, can use the stem as a handle, and often eat the banana with the peel on or bite straight in. It also states that the flower end is easier to pull apart when ripe, and that monkeys do not usually come across bananas in the wild. [S11]
- A fruit company also states that primates start at the bottom end. [S9]
- None of these is a behavioural study. The reports describe animals that were given bananas by people; the ecologist's point is that wild monkeys rarely meet the fruit at all. The name "monkey method" should be read as a nickname. **Unverified** as a description of wild primate behaviour.

## 2. Simulation method

**Everything in sections 2 and 3 is simulation output, not a measurement on fruit.**

### 2.1 Geometry

- A ripe banana was generated as a 3D model with Tencent HY 3D (text-to-3D, model version 3.1, 50,000 faces) and imported into Blender 3.6. The model file is not redistributed with this report; its centreline and radius profile are in `geom.json`.
- The centreline and radius profile of the model were measured and scaled so that the whole banana, stem included, is 200 mm long. This gives a body length of 155.5 mm and a maximum radius of 18.6 mm. The 200 mm length is an assumption.
- The peel of the model was cut along four lengthwise seams into four strips. The pulp is the same surface shrunk inward by the peel thickness (3.0 mm, assumed). A separate "peeled banana" model was requested from the generator twice; both results were unusable (a bottle shape and a half-peeled banana) and were not downloaded.

### 2.2 Mechanical model

- The banana is a mass-spring network of 22 rows along the fruit and 8 columns around it: a pulp core, a pulp surface, and a peel layer, plus a three-node stem and a flower-tip node.
- Springs carry force in proportion to stretch. Breakable springs fail when their force exceeds a strength. The breakable groups are: peel-to-pulp adhesion, the four seams between strips, the peel within a strip (a break here is counted as a peel fracture), the neck between stem and peel, and the cap at the flower tip.
- The model is integrated explicitly with a time step of 0.1 ms over 3.2 s: 1.2 s of opening followed by 2.0 s of pulling the peel away. Fingers and the knife are prescribed motions of chosen nodes; the reaction force on those nodes is recorded.
- Each method was run 6 times. Between runs the strength of every breakable property varies (10% per property, 12% per spring, log-normal), together with the direction and speed of the pulling motion and, for the knife, the cutting depth (mean 1.0 mm, s.d. 0.6 mm).

### 2.3 The four protocols

| Method | Opening motion | Peeling motion |
|---|---|---|
| Stem end | The stem tip is bent 150° about the neck while the body is held. | The stem and the three free strips are drawn down the fruit. |
| Flower end | Two opposite sides of the tip are pinched inward by 80% of the local radius and released. | Four strips are drawn from the tip toward the stem. |
| Twist | The lower half of the peel is rotated 110° against the upper half and pulled 14 mm apart. | Eight half-strips are drawn from the middle toward both ends. |
| Knife slit | A wedge travels along one seam, spreading it by 5 mm at the set depth. | The two cut edges are opened sideways and the pulp is lifted out. |

### 2.4 Assumed parameters

None of the values below comes from a measurement on banana tissue. Only the direction of two of them follows the sources: pulp is softer than peel [S5], and the seams are weakest at the flower tip [S4, unverified].

| Parameter | Value |
|---|---|
| Pulp radial stiffness | 1.2 N/mm |
| Peel stiffness along and across a strip | 6.0 N/mm |
| Peel fracture strength | 18.0 N |
| Seam strength: body / flower tip / stem end | 5.0 / 1.5 / 4.0 N |
| Peel-to-pulp adhesion strength, per node | 1.2 N |
| Neck strength, per spring | 14.0 N |
| Flower-tip cap strength, per spring | 2.5 N |
| Peel thickness | 3.0 mm |

### 2.5 Measured quantities and the verdict rule

- **Opening force (N):** peak reaction on the fingers or the knife during the opening phase. For the twist it is the torque divided by the mean peel radius.
- **Peak pulp indentation (mm):** the largest inward compression of any pulp surface point during the run.
- **Peel fractures (count):** peel springs broken inside a strip. Seams are not counted.
- **Peel released from pulp (%):** share of adhesion bonds broken at the end of the run.
- **Verdict rule:** each method is ranked 1 to 4 on opening force, pulp indentation and peel fractures, and the ranks are summed. The lowest sum wins.
- **"Peel released" is not part of the rule.** Two of the protocols end with the far end of the peel still held and cannot exceed about 85% by construction, so the quantity measures the protocol and not the method. The rule fixed before the first runs did include it; section 3.2 shows the outcome under that rule and two others.

### 2.6 Robustness sweep

The baseline parameters in 2.4 are assumptions, so the comparison was repeated on 100,000 virtual bananas (400,000 simulations). For each virtual banana, 16 material parameters (pulp stiffness, peel stiffness and fracture strength, the three seam strengths, adhesion stiffness and strength, neck, cap and stem stiffness and strength) were multiplied by independent random factors between 0.5 and 2.0, log-uniform. All four methods were then run on that same banana and ranked by the verdict rule. Ties share the win.

The sweep ran on one GPU with a batched implementation of the same model (Bananalysis Engine 1.0). The batched implementation was checked against the reference one on identical inputs for all four methods: opening force agreed to two decimals, and peel fracture counts were identical for the two end-first methods and the twist.

### 2.7 Hand travel

Hand travel is the path length of the gripping point over the whole protocol, taken from the baseline run shown in the video. It is reported in bananas for scale, with 1 banana = 19 cm, the middle of the 7 to 7-7/8 inch range for a medium banana. The model banana itself is 20 cm long with its stem. Hand travel is not part of the verdict rule.

## 3. Simulation results

Mean ± one standard deviation over 6 simulated runs per method.

| Method | Opening force (N) | Peak pulp indentation (mm) | Peel fractures (count) | Peel released (%) | Rank sum (three quantities) |
|---|---|---|---|---|---|
| Stem end | 3.3 ± 0.2 | 1.14 ± 0.05 | 3.8 ± 1.0 | 84 ± 1 | 8 |
| Flower end (pinch) | 15.0 ± 0.4 | 1.09 ± 0.17 | 0.0 ± 0.0 | 86 ± 1 | 6 |
| Twist | 70.1 ± 4.6 | 0.88 ± 0.11 | 21.8 ± 0.8 | 100 ± 0 | 9 |
| Knife slit | 35.4 ± 5.0 | 1.07 ± 0.07 | 1.2 ± 1.3 | 100 ± 0 | 7 |

Secondary simulation results:

| Method | Peeling force per grip (N) | Pulp points indented over 1 mm (%) | Seam length split (%) |
|---|---|---|---|
| Stem end | 2.5 ± 1.0 | 1.3 ± 0.7 | 9 ± 1 |
| Flower end (pinch) | 3.6 ± 0.9 | 0.7 ± 0.6 | 18 ± 0 |
| Twist | 2.8 ± 1.2 | 0.1 ± 0.2 | 21 ± 4 |
| Knife slit | 17.5 ± 5.2 | 1.6 ± 1.3 | 51 ± 1 |

The chart of the four headline quantities is in `results_chart.png`.

Reading the simulation results:

- **Opening force.** The stem end needed the least force (3.3 N) because the stem acts as a lever about the neck. The twist needed the most (70.1 N).
- **Pulp indentation.** The stem end, the flower end and the knife are within one standard deviation of each other (1.14, 1.09 and 1.07 mm). The model does not separate them on this quantity. The twist was lowest (0.88 mm).
- **Peel fractures.** The flower end produced none in any run. The stem end produced 3.8 on average. The twist produced 21.8; these include the circumferential break that the method is designed to make.
- **Peel released.** The twist and the knife reached 100%. The stem end and the flower end stop at about 85% because their protocol ends with the far end of the peel still held. This difference comes from the protocol, not from the peel.
- **No pulp fracture** occurred in any run, including the twist.

### 3.1 Robustness sweep: 100,000 virtual bananas (simulation results)

Shares are of the 100,000 virtual bananas; force, indentation and fractures are medians.

| Method | Ranked first | Ranked last | Mean rank sum | Force (N) | Indentation (mm) | Fractures |
|---|---|---|---|---|---|---|
| Flower end (pinch) | 56% | 0.01% | 5.9 | 15.7 | 1.15 | 0.0 |
| Stem end | 29% | 0.01% | 6.8 | 3.2 | 1.24 | 4.0 |
| Knife slit | 15% | 9% | 7.6 | 30.6 | 1.20 | 1.0 |
| Twist | 0% | 91% | 9.7 | 67.6 | 1.02 | 21.0 |

The medians with their 10th to 90th percentile ranges are plotted in `sweep_chart.png`.

Which method was best on each single quantity, as a share of the 100,000 virtual bananas:

| Quantity | Stem end | Flower end | Twist | Knife slit |
|---|---|---|---|---|
| Lowest opening force | 100% | 0% | 0% | 0% |
| Lowest pulp indentation | 9% | 11% | 69% | 11% |
| Fewest peel fractures | 1% | 76% | 0% | 23% |

Further readings from the 100,000 virtual bananas:

- The flower end produced no peel fracture at all on 99.6% of them. The stem end managed that on 2.1%.
- Pulp indentation from the stem end exceeded that from the flower end on 58% of bananas; the median difference is 0.05 mm.
- The twist fractured the pulp on 5.5% of bananas. No other method fractured it.
- Hand travel in the baseline run: stem end 1.7 bananas, flower end 1.5, twist 1.1, knife slit 0.3.
- Check on the seam assumption: in the 4,268 virtual bananas where the tip seam was at least 0.8 times as strong as the body seam, the flower end still ranked first on 58%, the stem end on 27%.

### 3.2 The result does not depend on the verdict rule

Share of the 100,000 virtual bananas on which each method ranks first, under four different rules:

| Verdict rule | Flower end | Stem end | Knife slit | Twist |
|---|---|---|---|---|
| Opening force, pulp indentation, peel fractures (this report) | 56.5% | 28.9% | 14.7% | 0.0% |
| The same three plus peel released (original rule) | 49.8% | 8.1% | 41.9% | 0.1% |
| Pulp indentation and peel fractures only | 57.5% | 6.4% | 35.0% | 1.0% |
| Opening force and peel fractures only | 93.2% | 6.5% | 0.3% | 0.0% |

The flower end ranks first more often than any other method under every one of the four. The first rule is the one used in this report. The second is the rule fixed before the first runs: on the six baseline runs per method it put the knife slit ahead by half a rank (8.5 against 9), and on 100,000 bananas the knife slit is second.

## 4. Conclusion

**In this simulation the flower end is the best way to open a banana.** It ranked first on 56% of the 100,000 virtual bananas and was ranked last on 8 of them, across a fourfold range of every assumed material property. The stem end ranked first on 29%, the knife slit on 15% and the twist on none; the twist ranked last on 91%.

What drives the result:

- The flower end fractured the peel least: it had the fewest peel fractures on 76% of the virtual bananas, and none at all in the baseline runs. The seams are weakest at the tip, so the peel splits along them and not across a strip.
- The stem end always needed the least opening force, because the stem works as a lever about the neck. It loses on peel fractures and on pulp indentation.
- The twist needs the most force and tears the peel around its whole circumference by design.
- The knife opens cleanly and costs more force than either end.

What the simulation does not support:

- That the stem end squashes the fruit much more than the flower end. In the baseline runs the two differ by 0.05 mm of peak indentation, inside the spread between runs, and the medians over the sweep are 1.24 mm and 1.15 mm.
- Any statement about real fruit. The result holds for the model over the tested range of properties.

The sources reviewed in section 1 contain no measurement that would settle the question either way.

## 5. Limitations

- **Simulation, not real bananas.** No fruit was opened or measured for this study.
- **A built-in assumption favours the flower end.** The model makes the seams weaker at the flower tip than along the body. This follows a brand blog [S4], not a measurement. The sweep varies both strengths independently by a factor of two each way, so the tip stays the weaker in most virtual bananas. In the 4,268 where it does not (tip at least 0.8 times the body), the order is unchanged, so within the sweep the result does not rest on this assumption. Outside that range it is untested.
- **Assumed parameters.** Stiffness, strength and adhesion values were chosen by the author, not measured. Different values would give different numbers and could change the order.
- **One geometry.** A single generated banana shape at one assumed size and one ripeness.
- **Coarse model.** 22 by 8 points per layer. The peel has no bending stiffness, there is no gravity, and the phloem strings are not modelled, so the claim about strings staying on the peel was not tested.
- **Prescribed hands.** Fingers and the knife follow fixed paths. Opening force for the twist and the knife depends strongly on those paths and on the assumed stiffness.
- **Protocol effects.** "Peel released" is capped near 85% for the two end-first methods by design.
- **Sample.** 6 baseline runs per method and 100,000 virtual bananas in the sweep, with variation drawn from assumed distributions. The sweep varies material values, not the structure of the model or the paths of the fingers.
- **Choice of verdict rule.** The rule used here is not the one fixed before the first runs. Section 3.2 shows that the flower end ranks first under both, and under two further variants.
- **The pulp model** is the peel surface shrunk inward, not a separately generated or scanned fruit.

## Sources

- [S1] Wikipedia, "Banana". https://en.wikipedia.org/wiki/Banana
- [S2] Tedium, "Strung Out" (Ernie Smith, 12 July 2017). https://tedium.co/2017/07/12/banana-peel-string-phloem-bundles
- [S3] Tasting Table, "The Real Name For Banana Strings And What They're Actually For" (Lauren Rothman, 1 April 2022). https://www.tastingtable.com/818445/the-real-name-for-banana-strings-and-what-theyre-actually-for
- [S4] Chiquita, "How to open a banana? They're fun to peel!" (30 November 2020). https://chiquita.com/blog/how-to-open-a-banana-theyre-fun-to-peel
- [S5] Jaiswal P. et al., "Prediction of textural attributes using color values of banana (Musa sapientum) during ripening", J Food Sci Technol 51(6):1179-1184. https://pmc.ncbi.nlm.nih.gov/articles/PMC4033748
- [S6] Imsabai W., Ketsa S., van Doorn W.G., "Physiological and biochemical changes during banana ripening and finger drop", Postharvest Biology and Technology 39(2):211-216, 2006 (abstract). https://agris.fao.org/search/zh/records/65df58577c7033e84bed8d0d
- [S7] Salazar B.M., Serrano E.P., "Etiology and postharvest control of finger drop disorder in 'Cuarenta Dias' banana (Musa acuminata AA Group)", Philippine Agricultural Scientist 96(2):163-171, 2013 (abstract). https://www.ukdr.uplb.edu.ph/journal-articles/2154
- [S8] Wikipedia, "Banana peel". https://en.wikipedia.org/wiki/Banana_peel
- [S9] Dole, "From Squish to Delish" (1 April 2025). https://www.dole.com/blog/from-squish-to-delish
- [S10] IFLScience, "Think You Know How To Peel A Banana? Think Again" (Rachael Funnell, 1 April 2022), quoting Business Insider. https://www.iflscience.com/plants-and-animals/think-you-know-how-to-peel-a-banana-think-again/
- [S11] Discover Wildlife, "You're eating bananas all wrong – here's why" (Freya Parr, 27 May 2025). https://www.discoverwildlife.com/animal-facts/mammals/how-monkeys-eat-bananas

All sources were opened and read on 21 December 2026. S6 and S7 were read as abstracts; the full papers were not available.
