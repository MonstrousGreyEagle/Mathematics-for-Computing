# Lab 2 - Task B, step 1: why and how to scale the data
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.preprocessing import MinMaxScaler, StandardScaler

SCRIPT_DIR = Path(__file__).resolve().parent
train = pd.read_csv(SCRIPT_DIR / "train.csv")
X = train.drop(columns="Label")

# 1. Ranges before scaling
print("Before scaling:")
print(X.describe().T[["min", "max"]].sort_values("max").iloc[[0, 1, -2, -1]], "\n")

# 2. Which features decide the Euclidean distance between two flows?
a, b = X.iloc[0], X.iloc[1]
share = (a - b) ** 2 / ((a - b) ** 2).sum()
print("Share of d2(a, b)^2, raw data:")
print(share.sort_values().tail(5).round(3), "\n")

# 3. Scale: log(1 + x) for heavy tails, then standardize (fit on train only)
X_log = np.log1p(X.clip(lower=0))       # -1 means "not observed" -> 0
X_std = pd.DataFrame(StandardScaler().fit_transform(X_log), columns=X.columns)
X_mm = pd.DataFrame(MinMaxScaler().fit_transform(X), columns=X.columns)

print("After log + standard scaling: mean and std of 3 features")
print(X_std[["Flow Duration", "Flow Bytes/s", "ACK Flag Count"]]
      .agg(["mean", "std"]).round(3), "\n")
print("After min-max scaling: min and max of the same features")
print(X_mm[["Flow Duration", "Flow Bytes/s", "ACK Flag Count"]]
      .agg(["min", "max"]).round(3), "\n")

a, b = X_std.iloc[0], X_std.iloc[1]
share = (a - b) ** 2 / ((a - b) ** 2).sum()
print("Share of d2(a, b)^2, scaled data:")
print(share.sort_values().tail(5).round(3))
