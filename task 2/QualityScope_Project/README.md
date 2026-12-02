# QualityScope: Manufacturing Defect and Process Yield Analytics

| Folder | What is inside |
| --- | --- |
| 00_brief | The project brief (PDF) |
| 01_report | Yield improvement action report (Markdown copy; export the Word or PDF version from the online doc) |
| 02_colab | Colab notebook (all steps) and the Step 1 dataset script |
| 03_dataset | Notes on the data; put your `data/` CSV folder here |
| 04_powerbi | DAX measures and relationship notes; put `QualityScope.pbix` here |
| 05_screenshots | Dashboard and model screenshots |

## How to reproduce
1. Open `02_colab/QualityScope_Colab.ipynb` in Google Colab and run the cells in order.
2. Download the zip from the last cell, and load the CSVs into Power BI.
3. Create the measures from `04_powerbi/DAX_measures.txt`.

## Deliverables
1. Quality analytics data mart: SQLite database and CSV tables (Steps 1 and 2).
2. Defect root-cause dashboard: `QualityScope.pbix` and the screenshots.
3. Yield improvement action report: `01_report`.

Note: line, shift, operator, SKU, supplier, units and defect counts are simulated. See the report, section 7.
