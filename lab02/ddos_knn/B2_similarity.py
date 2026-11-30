# Lab 2 - Task B, step 2: distances and similarity for all metrics
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import pairwise_distances
from sklearn.neighbors import NearestNeighbors

pd.set_option("display.width", 120)
pd.set_option("display.max_columns", None)

SCRIPT_DIR = Path(__file__).resolve().parent
train = pd.read_csv(SCRIPT_DIR / "train.csv")
test = pd.read_csv(SCRIPT_DIR / "test.csv")
scaler = StandardScaler().fit(np.log1p(train.drop(columns="Label").clip(lower=0)))
X_train = scaler.transform(np.log1p(train.drop(columns="Label").clip(lower=0)))
X_test = scaler.transform(np.log1p(test.drop(columns="Label").clip(lower=0)))
y_train, y_test = train["Label"].values, test["Label"].values

# 1. Distances from one query flow to 4 training flows, computed by hand
q = X_test[0]
B = X_train[:4]
diff = np.abs(B - q)
by_hand = {
    "L1 (Manhattan)":  diff.sum(axis=1),
    "L2 (Euclidean)":  np.sqrt((diff ** 2).sum(axis=1)),
    "L3 (Minkowski)":  (diff ** 3).sum(axis=1) ** (1 / 3),
    "Linf (Chebyshev)": diff.max(axis=1),
    "cosine distance": 1 - B @ q / (np.linalg.norm(B, axis=1) * np.linalg.norm(q)),
}
table = pd.DataFrame(by_hand, index=[f"x{i} ({y_train[i]})" for i in range(4)])
print("Query flow is", y_test[0])
print(table.round(3), "\n")

# 2. Check the hand formulas against scikit-learn
names = {"L1 (Manhattan)": "manhattan", "L2 (Euclidean)": "euclidean",
         "Linf (Chebyshev)": "chebyshev", "cosine distance": "cosine"}
for name, metric in names.items():
    sk = pairwise_distances([q], B, metric=metric)[0]
    print(f"{name:17s} matches scikit-learn: {np.allclose(sk, by_hand[name])}")
sk = pairwise_distances([q], B, metric="minkowski", p=3)[0]
print(f"{'L3 (Minkowski)':17s} matches scikit-learn: {np.allclose(sk, by_hand['L3 (Minkowski)'])}\n")

# 3. The 5 nearest training flows of the query, for each metric
metrics = {"L1": dict(metric="manhattan"), "L2": dict(metric="euclidean"),
           "L3": dict(metric="minkowski", p=3), "Linf": dict(metric="chebyshev"),
           "cosine": dict(metric="cosine")}
neighbors = {}
for name, params in metrics.items():
    nn = NearestNeighbors(n_neighbors=5, **params).fit(X_train)
    neighbors[name] = nn.kneighbors(X_test, return_distance=False)
    print(f"{name:6s}: neighbors {neighbors[name][0]}  labels {list(y_train[neighbors[name][0]])}")

# 4. Over all test flows: how many of the 5 neighbors are shared with L2?
print("\nAverage number of 5-NN shared with L2 (out of 5):")
for name in metrics:
    shared = [len(set(a) & set(b)) for a, b in zip(neighbors[name], neighbors["L2"])]
    print(f"{name:6s}: {np.mean(shared):.2f}")
