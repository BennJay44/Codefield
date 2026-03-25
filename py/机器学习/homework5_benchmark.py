from time import perf_counter

import numpy as np
from sklearn import datasets
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split as sk_train_test_split
from sklearn.neighbors import KNeighborsClassifier as SkKNN

from my_ml_lib import KNeighborsClassifier as CustomKNNAfter
from my_ml_lib import train_test_split as custom_split_after
from my_ml_lib_baseline import KNeighborsClassifier as CustomKNNBefore
from my_ml_lib_baseline import train_test_split as custom_split_before


def zscore_standardize(X_train, X_test):
    mean = X_train.mean(axis=0)
    std = X_train.std(axis=0)
    std_safe = std.copy()
    std_safe[std_safe == 0] = 1.0
    return (X_train - mean) / std_safe, (X_test - mean) / std_safe


def run_once(split_func, knn_cls, X, y, random_state, n_neighbors, test_size, scaling):
    t0 = perf_counter()
    X_train, X_test, y_train, y_test = split_func(
        X, y, test_size=test_size, random_state=random_state
    )
    t1 = perf_counter()

    if scaling:
        X_train, X_test = zscore_standardize(X_train, X_test)

    model = knn_cls(n_neighbors=n_neighbors)
    t2 = perf_counter()
    model.fit(X_train, y_train)
    t3 = perf_counter()
    y_pred = model.predict(X_test)
    t4 = perf_counter()

    return {
        "acc": accuracy_score(y_test, y_pred),
        "split": t1 - t0,
        "fit": t3 - t2,
        "predict": t4 - t3,
        "total": (t1 - t0) + (t3 - t2) + (t4 - t3),
        "y_test": y_test,
        "y_pred": y_pred,
    }


def summarize(records):
    metrics = ["acc", "split", "fit", "predict", "total"]
    stats = {}
    for metric in metrics:
        values = np.asarray([r[metric] for r in records], dtype=np.float64)
        stats[metric] = {
            "mean": float(values.mean()),
            "std": float(values.std(ddof=1)),
        }
    return stats


def benchmark_dataset(name, X, y, repeats=120, random_state=2003, n_neighbors=3, test_size=0.25, scaling=True):
    records_before = []
    records_after = []
    records_sk = []

    for _ in range(repeats):
        records_before.append(
            run_once(
                custom_split_before,
                CustomKNNBefore,
                X,
                y,
                random_state,
                n_neighbors,
                test_size,
                scaling,
            )
        )
        records_after.append(
            run_once(
                custom_split_after,
                CustomKNNAfter,
                X,
                y,
                random_state,
                n_neighbors,
                test_size,
                scaling,
            )
        )
        records_sk.append(
            run_once(
                sk_train_test_split,
                SkKNN,
                X,
                y,
                random_state,
                n_neighbors,
                test_size,
                scaling,
            )
        )

    stats_before = summarize(records_before)
    stats_after = summarize(records_after)
    stats_sk = summarize(records_sk)

    pred_equal_before_after = np.array_equal(records_before[0]["y_pred"], records_after[0]["y_pred"])
    pred_equal_after_sk = np.array_equal(records_after[0]["y_pred"], records_sk[0]["y_pred"])
    split_equal_after_sk = np.array_equal(records_after[0]["y_test"], records_sk[0]["y_test"])

    return {
        "dataset": name,
        "before": stats_before,
        "after": stats_after,
        "sk": stats_sk,
        "pred_equal_before_after": bool(pred_equal_before_after),
        "pred_equal_after_sk": bool(pred_equal_after_sk),
        "split_equal_after_sk": bool(split_equal_after_sk),
    }


def ms(value):
    return value * 1000.0


def print_result_block(title, result):
    before = result["before"]
    after = result["after"]
    sk = result["sk"]

    print(title)
    print("-" * 138)
    print(
        f"{'model':<14}{'acc(mean±std)':<24}{'split ms(mean±std)':<27}{'fit ms(mean±std)':<25}{'predict ms(mean±std)':<29}{'total ms(mean±std)':<27}"
    )
    print("-" * 138)

    print(
        f"{'before':<14}"
        f"{before['acc']['mean']:.6f}±{before['acc']['std']:.6f}{'':<8}"
        f"{ms(before['split']['mean']):.3f}±{ms(before['split']['std']):.3f}{'':<9}"
        f"{ms(before['fit']['mean']):.3f}±{ms(before['fit']['std']):.3f}{'':<8}"
        f"{ms(before['predict']['mean']):.3f}±{ms(before['predict']['std']):.3f}{'':<10}"
        f"{ms(before['total']['mean']):.3f}±{ms(before['total']['std']):.3f}"
    )
    print(
        f"{'after':<14}"
        f"{after['acc']['mean']:.6f}±{after['acc']['std']:.6f}{'':<8}"
        f"{ms(after['split']['mean']):.3f}±{ms(after['split']['std']):.3f}{'':<9}"
        f"{ms(after['fit']['mean']):.3f}±{ms(after['fit']['std']):.3f}{'':<8}"
        f"{ms(after['predict']['mean']):.3f}±{ms(after['predict']['std']):.3f}{'':<10}"
        f"{ms(after['total']['mean']):.3f}±{ms(after['total']['std']):.3f}"
    )
    print(
        f"{'sklearn':<14}"
        f"{sk['acc']['mean']:.6f}±{sk['acc']['std']:.6f}{'':<8}"
        f"{ms(sk['split']['mean']):.3f}±{ms(sk['split']['std']):.3f}{'':<9}"
        f"{ms(sk['fit']['mean']):.3f}±{ms(sk['fit']['std']):.3f}{'':<8}"
        f"{ms(sk['predict']['mean']):.3f}±{ms(sk['predict']['std']):.3f}{'':<10}"
        f"{ms(sk['total']['mean']):.3f}±{ms(sk['total']['std']):.3f}"
    )

    print("-" * 138)
    speedup_after_vs_before = before["total"]["mean"] / after["total"]["mean"]
    speed_ratio_after_vs_sk = after["total"]["mean"] / sk["total"]["mean"]
    print(f"after 相对 before 总耗时加速比: {speedup_after_vs_before:.3f}x")
    print(f"after 相对 sklearn 总耗时倍率: {speed_ratio_after_vs_sk:.3f}x")
    print(
        f"预测一致性(before==after / after==sklearn): "
        f"{result['pred_equal_before_after']} / {result['pred_equal_after_sk']}"
    )
    print(f"划分一致性(after==sklearn): {result['split_equal_after_sk']}")
    print()


def main():
    repeats = 120
    random_state = 2003
    n_neighbors = 3
    test_size = 0.25

    print("=== KNN 优化前后与 sklearn 对比基准 ===")
    print(
        f"参数: repeats={repeats}, random_state={random_state}, n_neighbors={n_neighbors}, test_size={test_size}, scaling=True"
    )
    print()

    datasets_to_test = [
        ("digits", datasets.load_digits),
        ("breast_cancer", datasets.load_breast_cancer),
    ]

    for name, loader in datasets_to_test:
        data = loader()
        result = benchmark_dataset(
            name,
            data.data,
            data.target,
            repeats=repeats,
            random_state=random_state,
            n_neighbors=n_neighbors,
            test_size=test_size,
            scaling=True,
        )
        print_result_block(f"[dataset: {name}]", result)


if __name__ == "__main__":
    main()
