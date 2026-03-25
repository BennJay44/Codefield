import numpy as np


def train_test_split(X, y, test_size=0.25, random_state=None, shuffle=True):
    X = np.asarray(X)
    y = np.asarray(y)

    if X.shape[0] != y.shape[0]:
        raise ValueError("X 和 y 的样本数必须一致")

    n_samples = X.shape[0]
    if n_samples < 2:
        raise ValueError("样本数至少为 2")

    if not 0 < test_size < 1:
        raise ValueError("test_size 必须在 (0, 1) 区间内")

    indices = np.arange(n_samples)

    if shuffle:
        rng = np.random.RandomState(random_state)
        rng.shuffle(indices)

    n_test = int(np.ceil(n_samples * test_size))
    n_test = max(1, min(n_test, n_samples - 1))

    test_indices = indices[:n_test]
    train_indices = indices[n_test:]

    X_train = X[train_indices]
    X_test = X[test_indices]
    y_train = y[train_indices]
    y_test = y[test_indices]

    return X_train, X_test, y_train, y_test


class KNeighborsClassifier:
    def __init__(self, n_neighbors=5):
        if n_neighbors < 1:
            raise ValueError("n_neighbors 必须大于等于 1")
        self.n_neighbors = n_neighbors
        self.X_train = None
        self.y_train = None
        self._train_sq_norms = None
        self._n_classes = None

    def fit(self, X, y):
        X = np.asarray(X)
        y = np.asarray(y)

        if X.shape[0] != y.shape[0]:
            raise ValueError("X 和 y 的样本数必须一致")

        if X.ndim != 2:
            raise ValueError("X 必须是二维数组")

        self.X_train = np.ascontiguousarray(X, dtype=np.float64)
        self.y_train = y
        self._train_sq_norms = np.sum(self.X_train * self.X_train, axis=1)
        self._n_classes = int(np.max(self.y_train.astype(int))) + 1
        return self

    def predict(self, X):
        if self.X_train is None or self.y_train is None:
            raise ValueError("请先调用 fit 再调用 predict")

        X = np.asarray(X, dtype=np.float64)
        if X.ndim == 1:
            X = X.reshape(1, -1)
        elif X.ndim != 2:
            raise ValueError("X 必须是一维或二维数组")

        if X.shape[1] != self.X_train.shape[1]:
            raise ValueError("预测数据的特征维度与训练数据不一致")

        X = np.ascontiguousarray(X)

        x_sq_norms = np.sum(X * X, axis=1)
        cross_term = X @ self.X_train.T
        distances_sq = (
            x_sq_norms[:, np.newaxis]
            + self._train_sq_norms[np.newaxis, :]
            - 2.0 * cross_term
        )
        np.maximum(distances_sq, 0.0, out=distances_sq)

        nearest_indices = np.argpartition(
            distances_sq, kth=self.n_neighbors - 1, axis=1
        )[:, : self.n_neighbors]
        nearest_labels = self.y_train[nearest_indices].astype(int, copy=False)

        n_samples = X.shape[0]
        votes = np.zeros((n_samples, self._n_classes), dtype=np.int32)
        row_indices = np.arange(n_samples)
        for neighbor_idx in range(self.n_neighbors):
            votes[row_indices, nearest_labels[:, neighbor_idx]] += 1

        return np.argmax(votes, axis=1)
