from time import perf_counter

import numpy as np
from sklearn import datasets
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split as sk_train_test_split
from sklearn.neighbors import KNeighborsClassifier as SkKNN

from my_ml_lib import KNeighborsClassifier, train_test_split


def zscore_standardize(X_train, X_test):
    mean = X_train.mean(axis=0)
    std = X_train.std(axis=0)
    std_safe = std.copy()
    std_safe[std_safe == 0] = 1.0
    return (X_train - mean) / std_safe, (X_test - mean) / std_safe


def benchmark_once_custom(X, y, random_state, n_neighbors, test_size, use_scaling):
    t0 = perf_counter()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )
    t1 = perf_counter()

    if use_scaling:
        X_train, X_test = zscore_standardize(X_train, X_test)

    clf = KNeighborsClassifier(n_neighbors=n_neighbors)
    t2 = perf_counter()
    clf.fit(X_train, y_train)
    t3 = perf_counter()
    y_pred = clf.predict(X_test)
    t4 = perf_counter()

    return {
        "acc": accuracy_score(y_test, y_pred),
        "split_time": t1 - t0,
        "fit_time": t3 - t2,
        "predict_time": t4 - t3,
        "total_time": (t1 - t0) + (t3 - t2) + (t4 - t3),
        "y_pred": y_pred,
        "y_test": y_test,
    }


def benchmark_once_sklearn(X, y, random_state, n_neighbors, test_size, use_scaling):
    t0 = perf_counter()
    X_train, X_test, y_train, y_test = sk_train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )
    t1 = perf_counter()

    if use_scaling:
        X_train, X_test = zscore_standardize(X_train, X_test)

    clf = SkKNN(n_neighbors=n_neighbors)
    t2 = perf_counter()
    clf.fit(X_train, y_train)
    t3 = perf_counter()
    y_pred = clf.predict(X_test)
    t4 = perf_counter()

    return {
        "acc": accuracy_score(y_test, y_pred),
        "split_time": t1 - t0,
        "fit_time": t3 - t2,
        "predict_time": t4 - t3,
        "total_time": (t1 - t0) + (t3 - t2) + (t4 - t3),
        "y_pred": y_pred,
        "y_test": y_test,
    }


def mean_metrics(records):
    keys = ["acc", "split_time", "fit_time", "predict_time", "total_time"]
    return {k: float(np.mean([rec[k] for rec in records])) for k in keys}


def evaluate_dataset(name, X, y, random_state=2003, n_neighbors=3, test_size=0.25, repeats=80, use_scaling=True):
    custom_records = []
    sklearn_records = []

    for _ in range(repeats):
        custom_records.append(
            benchmark_once_custom(X, y, random_state, n_neighbors, test_size, use_scaling)
        )
        sklearn_records.append(
            benchmark_once_sklearn(X, y, random_state, n_neighbors, test_size, use_scaling)
        )

    custom_mean = mean_metrics(custom_records)
    sklearn_mean = mean_metrics(sklearn_records)

    split_equal = np.array_equal(custom_records[0]["y_test"], sklearn_records[0]["y_test"])
    pred_equal = np.array_equal(custom_records[0]["y_pred"], sklearn_records[0]["y_pred"])

    return {
        "dataset": name,
        "custom": custom_mean,
        "sklearn": sklearn_mean,
        "split_equal": bool(split_equal),
        "pred_equal": bool(pred_equal),
        "acc_diff": abs(custom_mean["acc"] - sklearn_mean["acc"]),
        "speedup_total": sklearn_mean["total_time"] / custom_mean["total_time"],
        "speedup_predict": sklearn_mean["predict_time"] / custom_mean["predict_time"],
    }


def print_section(title, results):
    print(title)
    print("-" * 132)
    print(
        f"{'dataset':<15}{'custom_acc':<12}{'sk_acc':<12}{'acc_diff':<12}{'custom_total(ms)':<18}{'sk_total(ms)':<15}{'sk/custom':<10}{'pred_equal':<12}"
    )
    print("-" * 132)
    for r in results:
        print(
            f"{r['dataset']:<15}"
            f"{r['custom']['acc']:<12.6f}"
            f"{r['sklearn']['acc']:<12.6f}"
            f"{r['acc_diff']:<12.6f}"
            f"{r['custom']['total_time'] * 1000:<18.3f}"
            f"{r['sklearn']['total_time'] * 1000:<15.3f}"
            f"{r['speedup_total']:<10.3f}"
            f"{str(r['pred_equal']):<12}"
        )
    print("-" * 132)

    custom_avg_acc = np.mean([r["custom"]["acc"] for r in results])
    sk_avg_acc = np.mean([r["sklearn"]["acc"] for r in results])
    custom_avg_total = np.mean([r["custom"]["total_time"] for r in results]) * 1000
    sk_avg_total = np.mean([r["sklearn"]["total_time"] for r in results]) * 1000
    print(f"平均准确率(custom/sklearn): {custom_avg_acc:.6f} / {sk_avg_acc:.6f}")
    print(f"平均总耗时ms(custom/sklearn): {custom_avg_total:.3f} / {sk_avg_total:.3f}")
    print(f"平均耗时倍率(sk/custom): {sk_avg_total / custom_avg_total:.3f}")
    print()


def main():
    datasets_to_run = [
        ("iris", datasets.load_iris),
        ("wine", datasets.load_wine),
        ("breast_cancer", datasets.load_breast_cancer),
        ("digits", datasets.load_digits),
    ]

    random_state = 2003
    n_neighbors = 3
    test_size = 0.25
    repeats = 80

    print("=== 自定义库 vs sklearn：准确率 + 时间对比 ===")
    print(
        f"参数: n_neighbors={n_neighbors}, test_size={test_size}, random_state={random_state}, repeats={repeats}"
    )
    print("说明: sk/custom < 1 代表 sklearn 更快；=1 代表相当；>1 代表 sklearn 更慢。")
    print()

    raw_results = []
    scaled_results = []

    for name, loader in datasets_to_run:
        data = loader()
        raw_results.append(
            evaluate_dataset(
                name,
                data.data,
                data.target,
                random_state=random_state,
                n_neighbors=n_neighbors,
                test_size=test_size,
                repeats=repeats,
                use_scaling=False,
            )
        )
        scaled_results.append(
            evaluate_dataset(
                name,
                data.data,
                data.target,
                random_state=random_state,
                n_neighbors=n_neighbors,
                test_size=test_size,
                repeats=repeats,
                use_scaling=True,
            )
        )

    print_section("[A] 原始特征", raw_results)
    print_section("[B] 标准化特征", scaled_results)


if __name__ == "__main__":
    main()
