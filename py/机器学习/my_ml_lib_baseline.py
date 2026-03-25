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

    def fit(self, X, y):
        X = np.asarray(X)
        y = np.asarray(y)

        if X.shape[0] != y.shape[0]:
            raise ValueError("X 和 y 的样本数必须一致")

        if X.ndim != 2:
            raise ValueError("X 必须是二维数组")

        self.X_train = X
        self.y_train = y
        return self

    def predict(self, X):
        if self.X_train is None or self.y_train is None:
            raise ValueError("请先调用 fit 再调用 predict")

        X = np.asarray(X)
        if X.ndim == 1:
            X = X.reshape(1, -1)

        predictions = [self._predict_one(sample) for sample in X]
        return np.asarray(predictions)

    def _predict_one(self, sample):
        distances = np.linalg.norm(self.X_train - sample, axis=1)
        nearest_indices = np.argsort(distances)[: self.n_neighbors]
        nearest_labels = self.y_train[nearest_indices]

        nearest_labels = nearest_labels.astype(int)
        vote_count = np.bincount(nearest_labels)
        return np.argmax(vote_count)
