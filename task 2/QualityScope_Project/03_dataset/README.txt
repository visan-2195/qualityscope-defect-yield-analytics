DATASET

Real data   : UCI SECOM  https://archive.ics.uci.edu/dataset/179/secom  (files: secom.data, secom_labels.data)
Simulated   : line, shift, operator, SKU, supplier, units, defect type/counts, supplier material properties
              (fixed random seed = 42, so the same files are created every time)

The CSV tables are created by 02_colab/QualityScope_Colab.ipynb (Step 1):
  batch_log, inspection, machine_events, supplier_material, dim_line, dim_shift, dim_sku, dim_supplier, dim_operator
Step 3 of the notebook creates batch_alerts.csv, and Step 2b creates kpi_line_shift_week.csv.

Copy your own data/ folder from Colab into this folder (the Colab zip download from Step 5 contains it).
