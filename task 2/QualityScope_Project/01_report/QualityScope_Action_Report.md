# QualityScope: Yield Improvement Action Report

Dec 2, 2026

## 1. Introduction

In this project I used factory data to find where defects happen and why. QualityScope is a quality analytics system. I built a data model, four quality KPIs and a Power BI dashboard, and I used them to suggest ways to reduce scrap and improve first-pass yield (FPY).

This report explains what data I used, what I found and what I recommend the quality team should do.

## 2. Data and tools

I used one real dataset and added simulated columns for the factory details that the real data does not have.

- **Real data:** the UCI SECOM semiconductor dataset. It has 1,567 production entities, 590 sensor readings each, a pass/fail result (104 fails, 1,463 passes) and a timestamp.
- **Simulated data:** line (L1 to L4), shift, operator, SKU, supplier, units produced, defect type, defect counts and supplier material properties. I generated these with a fixed random seed, so the results can be repeated.
- **Batches:** I treated each SECOM row as one batch of 100 to 200 units.
- **Process parameters:** I picked the four SECOM sensors most linked to failures and renamed them temperature, pressure, speed and vibration index.

**Tools:** Python in Google Colab to build the data, SQLite for the data mart, and Power BI for the dashboard.

## 3. KPI baseline

Across all 1,567 batches, about 97% of units pass first time and about 25,830 units in every million have a defect.

| KPI | What it means | Value |
| --- | --- | --- |
| FPY | Units that passed first time, divided by units produced | 97% |
| Defect ppm | Defects per million units inspected | 25.83K |
| Scrap % | Units scrapped, divided by units produced | 0.99% |
| Rework rate | Units reworked, divided by units produced | 1.60% |

I used these numbers as the starting point to compare lines, shifts and suppliers.

## 4. Key findings

The highest-risk place in the plant is Line L3 on the Night shift, with 45,697 defect ppm. That is almost double the plant average.

### 4.1 Line and shift

| Line | Defect ppm | Shift | Defect ppm |
| --- | --- | --- | --- |
| L1 | 23,246 | Morning | 22,908 |
| L2 | 22,531 | Evening | 24,005 |
| L3 | 34,509 | Night | 30,940 |
| L4 | 22,084 | | |

L3 is the worst line and Night is the worst shift. On the Night shift the four lines score L1 27,241, L2 24,845, L3 45,697 and L4 24,362 ppm. Night also has higher scrap (1.20%) and rework (1.90%) than the plant average.

### 4.2 Defect types

Burr is the biggest defect type overall, followed by Misalignment and Surface scratch. On the Night shift the order changes: Porosity and Crack move up and Misalignment drops to last.

### 4.3 Supplier

Supplier-B is the worst supplier on both measures: about 31K defect ppm and about 1.2% scrap, compared with about 22K ppm and about 0.85% scrap for Supplier-A and Supplier-C. I did not run a significance test on this, so I treat it as a strong pattern and not a proven fact.

### 4.4 Process parameters

Batches in the top third of each parameter had more defects than batches in the bottom third.

| Parameter | Low | Mid | High | High vs. Low |
| --- | --- | --- | --- | --- |
| Temperature index | 22,195 | 23,236 | 32,398 | about +46% |
| Pressure index | 22,062 | 23,152 | 32,767 | about +49% |
| Speed index | 23,340 | 24,816 | 29,658 | about +27% |
| Vibration index | 24,156 | 25,411 | 28,260 | about +17% |

For temperature and pressure the jump happens only in the High third, which looks like a limit that should be watched. The simple correlations were weak (0.007 to 0.072) because only about 6% of batches fail, so I used the bucket comparison as the main evidence.

### 4.5 Scrap and rework

Of all the units lost, about 62% were reworked and about 38% were scrapped. Rework is the bigger loss, so catching problems earlier would save the most.

## 5. Abnormal batches and alert thresholds

I flagged 84 of the 1,567 batches (5.4%) as abnormal: 57 CRITICAL and 27 WARNING.

For each line I worked out the average defect ppm and the standard deviation (SD). A batch is **WARNING** if its ppm is above the average plus 2 SD, and **CRITICAL** if it is above the average plus 3 SD.

There are more CRITICAL than WARNING batches because failed batches jump far above the line average instead of landing in the middle band. In the alert table on the dashboard, many of the flagged batches are on the Night shift and from Supplier-B.

## 6. Recommended preventive actions

I recommend five checks, ordered by how much risk they cover.

| Risk condition | Preventive check | Evidence |
| --- | --- | --- |
| Line L3 on the Night shift | Add an in-shift inspection and review the machine setup at the start of the shift | 45,697 ppm, highest in the plant |
| Temperature or pressure index in the top third | Do an extra inspection and confirm the machine setpoints before the batch continues | About 46% to 49% more defects than the bottom third |
| Supplier-B material lots | Run an incoming inspection on moisture and purity before using a lot | About 31K ppm and 1.2% scrap, the highest of the three suppliers |
| Batch flagged WARNING | Inspect the next batch on the same line | Above the line average plus 2 SD |
| Batch flagged CRITICAL | Hold the batch and escalate to the line supervisor | Above the line average plus 3 SD |

Because rework is the biggest loss (about 62% of lost units), the in-shift checks should come first.

## 7. Limitations

These results show that the method works, but they are not facts about a real plant.

- The line, shift, operator, SKU, supplier, units and defect counts are simulated. Some of them were linked to the real SECOM fail result on purpose, so patterns such as L3, Night and Supplier-B are partly built into the data.
- The four process parameters are anonymous SECOM sensors. The names temperature, pressure, speed and vibration are labels I gave them.
- The data shows links, not causes. A high sensor value goes with more defects, but I cannot say it causes them.
- SECOM covers about four months in 2008, so I could not study a long weekly trend.
- I did not run a significance test on the supplier difference.

## 8. Conclusion and next steps

The data points to three places to act first: Line L3 on the Night shift, Supplier-B material, and batches with high temperature or pressure. Adding in-shift checks and an incoming inspection for these should lower scrap and rework and raise FPY above the current 97%.

With real plant data, my next steps would be:

1. Replace the simulated columns with real line, shift, operator and supplier records.
2. Test the supplier difference with a significance test.
3. Track FPY against a 95% target every week and review the alert thresholds.
