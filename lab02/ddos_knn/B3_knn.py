"""Compare KNN distance metrics, evaluate the best model, and save a chart."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler


METRICS = {
    "L1": {"metric": "manhattan"},
    "L2": {"metric": "euclidean"},
    "L3": {"metric": "minkowski", "p": 3},
    "Linf": {"metric": "chebyshev"},
    "cosine": {"metric": "cosine"},
}
SCRIPT_DIR = Path(__file__).resolve().parent


def log1p_clipped(values: np.ndarray) -> np.ndarray:
    """Clip CIC-IDS2017's -1 sentinels, then log-transform heavy-tailed values."""
    return np.log1p(np.clip(values, a_min=0, a_max=None))


def read_split(path: Path) -> tuple[np.ndarray, np.ndarray, list[str], list[str]]:
    frame = pd.read_csv(path, low_memory=False)
    labels = {str(column).strip().lower(): column for column in frame.columns}
    label_column = labels.get("label")
    if label_column is None:
        raise ValueError(f"No Label column found in {path}")
    feature_names = [column for column in frame.columns if column != label_column]
    if not feature_names:
        raise ValueError(f"No feature columns found in {path}")
    features = frame[feature_names].apply(pd.to_numeric, errors="coerce")
    features = features.replace([np.inf, -np.inf], np.nan).fillna(0.0)
    x = features.to_numpy(dtype=np.float64)
    y = frame[label_column].astype(str).str.strip().to_numpy()
    return x, y, feature_names, sorted(np.unique(y).tolist())


def make_model(metric_args: dict[str, object], scaled: bool, neighbors: int):
    classifier = KNeighborsClassifier(
        n_neighbors=neighbors,
        n_jobs=1,
        **metric_args,
    )
    if scaled:
        return make_pipeline(
            FunctionTransformer(log1p_clipped),
            StandardScaler(),
            classifier,
        )
    return classifier


def run(args: argparse.Namespace) -> dict[str, object]:
    x_train, y_train, feature_names, train_labels = read_split(Path(args.train))
    x_test, y_test, test_features, test_labels = read_split(Path(args.test))
    if feature_names != test_features:
        raise ValueError("Train and test CSVs must have identical feature columns in the same order")
    if train_labels != test_labels:
        raise ValueError("Train and test splits must contain the same classes")
    if len(train_labels) != 2:
        raise ValueError(f"Expected a binary dataset, found labels: {train_labels}")
    if len(y_train) < args.neighbors:
        raise ValueError("Training split has fewer rows than --neighbors")

    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=args.seed)
    scores: dict[str, dict[str, float]] = {}
    best_score = -1.0
    best_name = ""
    best_scaled = False
    for name, metric_args in METRICS.items():
        scores[name] = {}
        for scaled in (False, True):
            model = make_model(metric_args, scaled, args.neighbors)
            cv_scores = cross_val_score(
                model,
                x_train,
                y_train,
                scoring="f1_macro",
                cv=folds,
                n_jobs=1,
            )
            mean_score = float(cv_scores.mean())
            variant = "scaled" if scaled else "unscaled"
            scores[name][variant] = mean_score
            if mean_score > best_score:
                best_score = mean_score
                best_name = name
                best_scaled = scaled

    labels = ["BENIGN", "DDoS"] if set(train_labels) == {"BENIGN", "DDoS"} else train_labels
    best_predictions = None
    test_confusions: dict[str, np.ndarray] = {}
    selected_scaling: dict[str, bool] = {}
    for name, metric_args in METRICS.items():
        scaled = scores[name]["scaled"] >= scores[name]["unscaled"]
        selected_scaling[name] = scaled
        model = make_model(metric_args, scaled, args.neighbors)
        model.fit(x_train, y_train)
        predictions = model.predict(x_test)
        test_confusions[name] = confusion_matrix(y_test, predictions, labels=labels)
        if name == best_name and scaled == best_scaled:
            best_predictions = predictions
    assert best_predictions is not None
    test_macro_f1 = float(f1_score(y_test, best_predictions, labels=labels, average="macro"))
    accuracy = float(accuracy_score(y_test, best_predictions))

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure = plt.figure(figsize=(17, 8), constrained_layout=True)
    grid = figure.add_gridspec(2, len(METRICS), height_ratios=[1, 1.2])
    bar_axis = figure.add_subplot(grid[0, :])
    metric_names = list(METRICS)
    positions = np.arange(len(metric_names))
    bar_width = 0.34
    unscaled_scores = [scores[name]["unscaled"] for name in metric_names]
    scaled_scores = [scores[name]["scaled"] for name in metric_names]
    bar_axis.bar(
        positions - bar_width / 2,
        unscaled_scores,
        bar_width,
        label="CV F1 no scaling",
    )
    bar_axis.bar(
        positions + bar_width / 2,
        scaled_scores,
        bar_width,
        label="CV F1 scaled",
    )
    bar_axis.set_xticks(positions, metric_names)
    bar_axis.set_ylim(0.95, 1.0)
    bar_axis.set_xlabel("metric")
    bar_axis.set_ylabel("macro-F1 (5-fold CV)")
    bar_axis.set_title(f"KNN (k = {args.neighbors}) with different metrics")
    bar_axis.legend(loc="lower center", bbox_to_anchor=(0.5, -0.27), ncol=2)

    matrix_axes = [figure.add_subplot(grid[1, index]) for index in range(len(METRICS))]
    vmax = max(int(matrix.max()) for matrix in test_confusions.values())
    image = None
    for matrix_axis, name in zip(matrix_axes, METRICS):
        matrix = test_confusions[name]
        image = matrix_axis.imshow(matrix, cmap="viridis", vmin=0, vmax=vmax)
        matrix_axis.set_xticks(np.arange(len(labels)), labels, rotation=25, ha="right")
        matrix_axis.set_yticks(np.arange(len(labels)), labels)
        matrix_axis.set_xlabel("Predicted")
        matrix_axis.set_ylabel("True")
        variant = "scaled" if selected_scaling[name] else "unscaled"
        matrix_axis.set_title(f"{name} ({variant})")
        threshold = matrix.max() / 2
        for row in range(matrix.shape[0]):
            for column in range(matrix.shape[1]):
                matrix_axis.text(
                    column,
                    row,
                    f"{matrix[row, column]}",
                    ha="center",
                    va="center",
                    color="white" if matrix[row, column] < threshold else "purple",
                )
    figure.colorbar(image, ax=matrix_axes, shrink=0.8, label="flows")
    figure.savefig(output_path, dpi=160, bbox_inches="tight")
    plt.close(figure)

    print("5-fold cross-validation macro-F1:")
    for name in metric_names:
        print(f"  {name:6s} no scaling={scores[name]['unscaled']:.4f}  scaled={scores[name]['scaled']:.4f}")
    print(f"Best CV model: {best_name}, {'scaled' if best_scaled else 'unscaled'} (macro-F1={best_score:.4f})")
    print(f"Test accuracy: {accuracy:.4%}")
    print(f"Test macro-F1: {test_macro_f1:.4f}")
    print("Best model confusion matrix (rows=true, columns=predicted):")
    print(confusion_matrix(y_test, best_predictions, labels=labels))
    print(classification_report(y_test, best_predictions, labels=labels, zero_division=0))
    print("Test confusion matrices by metric (rows=true, columns=predicted):")
    for name, matrix in test_confusions.items():
        variant = "scaled" if selected_scaling[name] else "unscaled"
        print(f"  {name} ({variant}):\n{matrix}")
    print(f"Saved chart: {output_path}")
    return {
        "cv_macro_f1": scores,
        "best_metric": best_name,
        "best_scaled": best_scaled,
        "test_accuracy": accuracy,
        "test_macro_f1": test_macro_f1,
        "confusion_matrix": confusion_matrix(y_test, best_predictions, labels=labels).tolist(),
        "test_confusion_matrices": {
            name: matrix.tolist() for name, matrix in test_confusions.items()
        },
        "chart": str(output_path),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", default=str(SCRIPT_DIR / "train.csv"), help="Training CSV produced by B0")
    parser.add_argument("--test", default=str(SCRIPT_DIR / "test.csv"), help="Test CSV produced by B0")
    parser.add_argument("--neighbors", type=int, default=5)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output", default=str(SCRIPT_DIR / "taskB_knn_results.png"))
    return parser


if __name__ == "__main__":
    parsed = build_parser().parse_args()
    if parsed.neighbors < 1:
        raise SystemExit("error: --neighbors must be at least 1")
    try:
        run(parsed)
    except (FileNotFoundError, ValueError) as error:
        raise SystemExit(f"error: {error}") from error
