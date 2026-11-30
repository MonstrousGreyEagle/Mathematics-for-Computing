# CIC-IDS2017 distance metrics and KNN

This folder contains the four steps for the CIC-IDS2017 Friday afternoon DDoS
flow exercise. The scripts read and write their CSVs beside the scripts, so you
can launch them from any working directory.

## Run the workflow

From the repository root:

```sh
python -m pip install -r ddos_knn/requirements.txt
python ddos_knn/B0_prepare_data.py
python ddos_knn/B1_scaling.py
python ddos_knn/B2_similarity.py
python ddos_knn/B3_knn.py
```

`B0_prepare_data.py` removes identifiers, constant columns, invalid and
duplicate rows, keeps 50,000 flows per class, and makes a stratified 75/25
train/test split. It writes `train.csv` and `test.csv` into `ddos_knn/`.
`B1_scaling.py` and `B2_similarity.py` use these files. `B3_knn.py`
compares k-nearest-neighbor models with `k = 5` using L1, L2, L3, L-infinity,
and cosine distances.

## B3 comparison and chart

For each distance metric, B3 reports five-fold cross-validation macro-F1 with
raw features (no scaling) and scaled features. Here, **scaled** means negative
values are clamped to zero, then `log1p` is applied, then `StandardScaler` is
fit and applied. The scaler is fit inside each CV fold. B3 selects the best
metric/scaling combination by
CV score, evaluates it once on `test.csv`, and prints accuracy, macro-F1,
confusion matrix, and the classification report. For each distance metric,
B3 selects its better scaled or unscaled variant from the CV results and
evaluates that variant on the same test split.

For each class `c`:

```text
TP_c        = correctly predicted rows of class c
FP_c        = rows predicted as class c that belong to another class
FN_c        = rows of class c predicted as another class
precision_c = TP_c / (TP_c + FP_c)
recall_c    = TP_c / (TP_c + FN_c)
F1_c        = 2 * precision_c * recall_c / (precision_c + recall_c)
macro_F1    = (F1_BENIGN + F1_DDoS) / 2
```

Macro-F1 gives both classes equal weight. The scorer treats undefined class
scores as zero.

The chart `taskB_knn_results.png` contains paired CV macro-F1 bars for all five
distance methods and a test confusion matrix for each method. Each matrix title
also shows whether the scaled or unscaled variant was selected by CV. The CV
best model may vary when input data or split changes.

You can choose different split files, neighbor count, seed, or chart path:

```sh
python ddos_knn/B3_knn.py --train ddos_knn/train.csv --test ddos_knn/test.csv \
  --neighbors 5 --seed 0 --output ddos_knn/taskB_knn_results.png
```

Dependencies are listed in `requirements.txt`. Identifiers, addresses, ports,
timestamps, protocol codes, constant columns, and invalid rows are removed by
the preparation step to keep the classifier focused on flow measurements.
