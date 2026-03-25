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

    X_train_scaled = (X_train - mean) / std_safe
    X_test_scaled = (X_test - mean) / std_safe
    return X_train_scaled, X_test_scaled


def evaluate_dataset(dataset_name, X, y, random_state=2003, n_neighbors=3, test_size=0.25):
    X_train_my, X_test_my, y_train_my, y_test_my = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
    )
    my_clf = KNeighborsClassifier(n_neighbors=n_neighbors)
    my_clf.fit(X_train_my, y_train_my)
    y_pred_my = my_clf.predict(X_test_my)
    acc_my = accuracy_score(y_test_my, y_pred_my)

    X_train_sk, X_test_sk, y_train_sk, y_test_sk = sk_train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
    )
    sk_clf = SkKNN(n_neighbors=n_neighbors)
    sk_clf.fit(X_train_sk, y_train_sk)
    y_pred_sk = sk_clf.predict(X_test_sk)
    acc_sk = accuracy_score(y_test_sk, y_pred_sk)

    same_split = (
        (X_train_my == X_train_sk).all()
        and (X_test_my == X_test_sk).all()
        and (y_train_my == y_train_sk).all()
        and (y_test_my == y_test_sk).all()
    )
    same_pred = (y_pred_my == y_pred_sk).all() if same_split else False

    return {
        "dataset": dataset_name,
        "custom_acc": acc_my,
        "sklearn_acc": acc_sk,
        "same_split": same_split,
        "same_pred": same_pred,
        "acc_diff": abs(acc_my - acc_sk),
    }


def evaluate_dataset_scaled(dataset_name, X, y, random_state=2003, n_neighbors=3, test_size=0.25):
    X_train_my, X_test_my, y_train_my, y_test_my = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
    )
    X_train_my, X_test_my = zscore_standardize(X_train_my, X_test_my)

    my_clf = KNeighborsClassifier(n_neighbors=n_neighbors)
    my_clf.fit(X_train_my, y_train_my)
    y_pred_my = my_clf.predict(X_test_my)
    acc_my = accuracy_score(y_test_my, y_pred_my)

    X_train_sk, X_test_sk, y_train_sk, y_test_sk = sk_train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
    )
    X_train_sk, X_test_sk = zscore_standardize(X_train_sk, X_test_sk)

    sk_clf = SkKNN(n_neighbors=n_neighbors)
    sk_clf.fit(X_train_sk, y_train_sk)
    y_pred_sk = sk_clf.predict(X_test_sk)
    acc_sk = accuracy_score(y_test_sk, y_pred_sk)

    same_split = (
        (X_train_my == X_train_sk).all()
        and (X_test_my == X_test_sk).all()
        and (y_train_my == y_train_sk).all()
        and (y_test_my == y_test_sk).all()
    )
    same_pred = (y_pred_my == y_pred_sk).all() if same_split else False

    return {
        "dataset": dataset_name,
        "custom_acc": acc_my,
        "sklearn_acc": acc_sk,
        "same_split": same_split,
        "same_pred": same_pred,
        "acc_diff": abs(acc_my - acc_sk),
    }


def main():
    tasks = [
        ("iris", datasets.load_iris),
        ("wine", datasets.load_wine),
        ("breast_cancer", datasets.load_breast_cancer),
        ("digits", datasets.load_digits),
    ]

    results_raw = []
    results_scaled = []
    for name, loader in tasks:
        data = loader()
        results_raw.append(evaluate_dataset(name, data.data, data.target))
        results_scaled.append(evaluate_dataset_scaled(name, data.data, data.target))

    print("=== 多数据集对比（自定义库 vs sklearn）===")
    print("参数: n_neighbors=3, test_size=0.25, random_state=2003")
    print("[A] 原始特征")
    print("-" * 86)
    print(
        f"{'dataset':<15}{'custom_acc':<18}{'sklearn_acc':<18}{'same_split':<15}{'same_pred':<12}"
    )
    print("-" * 86)

    for item in results_raw:
        print(
            f"{item['dataset']:<15}"
            f"{item['custom_acc']:<18.6f}"
            f"{item['sklearn_acc']:<18.6f}"
            f"{str(item['same_split']):<15}"
            f"{str(item['same_pred']):<12}"
        )

    print("-" * 86)
    avg_custom_raw = sum(item["custom_acc"] for item in results_raw) / len(results_raw)
    avg_sklearn_raw = sum(item["sklearn_acc"] for item in results_raw) / len(results_raw)
    print(f"平均准确率(自定义库): {avg_custom_raw:.6f}")
    print(f"平均准确率(sklearn): {avg_sklearn_raw:.6f}")

    print("\n[B] 标准化后特征（更适合KNN）")
    print("-" * 86)
    print(
        f"{'dataset':<15}{'custom_acc':<18}{'sklearn_acc':<18}{'same_split':<15}{'same_pred':<12}"
    )
    print("-" * 86)

    for item in results_scaled:
        print(
            f"{item['dataset']:<15}"
            f"{item['custom_acc']:<18.6f}"
            f"{item['sklearn_acc']:<18.6f}"
            f"{str(item['same_split']):<15}"
            f"{str(item['same_pred']):<12}"
        )

    print("-" * 86)
    avg_custom_scaled = sum(item["custom_acc"] for item in results_scaled) / len(results_scaled)
    avg_sklearn_scaled = sum(item["sklearn_acc"] for item in results_scaled) / len(results_scaled)
    print(f"平均准确率(自定义库): {avg_custom_scaled:.6f}")
    print(f"平均准确率(sklearn): {avg_sklearn_scaled:.6f}")


if __name__ == "__main__":
    main()
