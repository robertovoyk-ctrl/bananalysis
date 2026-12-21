# Bananalysis

**Which end opens a banana best? 100,000 virtual bananas, 400,000 simulations.**

A mass-spring model of one banana and four ways of opening it: from the stem, from the flower end, by twisting, and with a knife slit. Every virtual banana gets its own peel, pulp and stem, and is opened all four ways.

**[Peel a banana yourself](https://robertovoyk-ctrl.github.io/bananalysis/)** in the browser: drag the stem, the tip or the peel, or run the Lab and repeat the study on your own machine.

<p>
  <img src="media/first_frame.png" width="420" alt="Opening of the video: a banana under the analysis mesh with the line You open bananas from the wrong end">
  <img src="media/mosaic.png" width="420" alt="100,000 squares per field, one per virtual banana: peel torn on 97,852 from the stem end and on 381 from the other end">
</p>

The 19-second video is in [`media/bananalysis_19s.mp4`](media/bananalysis_19s.mp4).

## Result

Share of the 100,000 virtual bananas on which a method ranks first. The ranking is a rank sum over three quantities: opening force, pulp indentation and peel fractures. Lower is better on all three.

| Method | Ranked first | Ranked last | Opening force (median) | Peel fractures (median) | Hand travel |
|---|---|---|---|---|---|
| Flower end | 56.5% | 0.01% | 15.7 N | 0 | 1.5 bananas |
| Stem end | 28.9% | 0.01% | 3.2 N | 4 | 1.7 bananas |
| Knife slit | 14.7% | 8.5% | 30.6 N | 1 | 0.3 bananas |
| Twist | 0% | 91.5% | 67.6 N | 21 | 1.1 bananas |

- The stem needs the least force on every one of the 100,000 bananas. It works as a lever.
- The flower end has the fewest peel fractures on 76% of them, and no peel fracture at all on 99.6%. The stem end manages a clean peel on 2.1%.
- Hand travel is measured in bananas, for scale: 1 banana = 19 cm.
- The flower end ranks first under all four verdict rules we tried, including the one fixed before the first runs. The table is in section 3.2 of the report.

![The sweep: share ranked first, and medians with 10th to 90th percentile ranges](report/sweep_chart.png)

## Notes on the video

- **"You open bananas from the wrong end. 72% of people do."** YouGov asked 8,771 U.S. adults on 28 May 2025 which end they would open a banana from: 72% said the end with the stem, 20% the other end, 8% were not sure ([source](https://yougov.com/en-us/daily-results/20250528-e38b8-2)). "The wrong end" is the conclusion of this study, not of the poll.
- **"The other end"** in the video is the flower end in this repository: the end opposite the stem.
- **"We peeled 100,000 bananas."** Virtual ones. See the next section.
- **97.9% and 0.4%** are the shares of the 100,000 virtual bananas with at least one peel fracture: 97,852 when opened from the stem, 381 when opened from the other end.
- **5, 0, 22 and 2 tears** belong to the one banana shown in the video. Over all 100,000 the medians are 4, 0, 21 and 1, as in the table above.
- **"Peak" in the four-way panel** (7, 15, 66 and 32 N) is the highest pull force during the whole peel of that one banana. The table above gives a different quantity: the force needed to open the peel in the first place.

## This is a simulation

No real bananas were tested. The material parameters (peel strength, peel-to-pulp adhesion, stiffness) are assumptions, not measurements. To keep the result from resting on one set of guesses, each of the 16 parameters is drawn at random between half and double its baseline for every virtual banana.

One assumption favours the flower end: the model makes the seams of the peel weaker at the tip than along the body. That follows a fruit company's blog, not a measurement. The data allow one check on it: in the 4,268 virtual bananas where the tip seam came out at least 0.8 times as strong as the body seam, the flower end still ranks first on 58%. Beyond that range it is untested.

The full method, the sources and the limitations are in the [report](report/report_study_001.pdf).

## What is in this repository

| Path | What it is |
|---|---|
| `docs/index.html` | The interactive page: peel a banana by hand, run the four scripted methods, or run the Lab. One file, no server; it loads one 3D library from a CDN. |
| `engine/sim.py` | Reference model in NumPy. |
| `engine/simb.py` | The same model in batches (PyTorch, CPU or GPU). |
| `engine/banana_driver.py` | The 100,000-banana sweep, as it was run in Google Colab. |
| `engine/worker.js` | The same model in JavaScript, used by the Lab on the page. |
| `engine/geom.json` | Centreline and radius profile of the banana. |
| `data/banana_100k_results.npz` | One row per virtual banana: 16 parameter multipliers and five measured quantities for each method. |
| `data/summary.json` | Summary of the sweep. |
| `report/` | The report (PDF and Markdown) and the chart. |
| `media/` | Two stills and the 19-second video. |

## Run it

One banana per method, reference model:

```bash
cd engine
python3 sim.py stem bottom twist knife
```

Check the batched model against the reference on identical bananas:

```bash
python3 simb.py
```

Read the sweep results:

```python
import numpy as np
z = np.load("data/banana_100k_results.npz")
print(np.median(z["stem__open_force_N"]), np.median(z["bottom__peel_tears"]))
```

`sim.py` needs NumPy. `simb.py` also needs PyTorch. The sweep in `banana_driver.py` was run on one NVIDIA A100 in about 3.4 hours.

## License

Code is under the MIT License: use it, change it, ship it, keep the notice. See `LICENSE`.

## Author

Bubo. Bananalysis Engine 1.0.
