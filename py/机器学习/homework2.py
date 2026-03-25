from sklearn import datasets
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split as sk_train_test_split
from sklearn.neighbors import KNeighborsClassifier as SkKNN

from my_ml_lib import KNeighborsClassifier, train_test_split


# 读取数据
iris = datasets.load_iris()
X = iris.data
y = iris.target

# 参数保持与 homework1 一致
random_state = 2003
n_neighbors = 3

# ----------------------
# 1) 使用你自己写的库
# ----------------------
X_train_my, X_test_my, y_train_my, y_test_my = train_test_split(
    X, y, random_state=random_state
)
my_clf = KNeighborsClassifier(n_neighbors=n_neighbors)
my_clf.fit(X_train_my, y_train_my)
y_pred_my = my_clf.predict(X_test_my)
acc_my = accuracy_score(y_test_my, y_pred_my)

# ----------------------
# 2) 使用 sklearn 官方实现
# ----------------------
X_train_sk, X_test_sk, y_train_sk, y_test_sk = sk_train_test_split(
    X, y, random_state=random_state
)
sk_clf = SkKNN(n_neighbors=n_neighbors)
sk_clf.fit(X_train_sk, y_train_sk)
y_pred_sk = sk_clf.predict(X_test_sk)
acc_sk = accuracy_score(y_test_sk, y_pred_sk)

# ----------------------
# 3) 对比展示
# ----------------------
same_split = (
    (X_train_my == X_train_sk).all()
    and (X_test_my == X_test_sk).all()
    and (y_train_my == y_train_sk).all()
    and (y_test_my == y_test_sk).all()
)

same_pred = (y_pred_my == y_pred_sk).all() if same_split else False

print("=== 对比结果 ===")
print(f"自定义库准确率: {acc_my:.15f}")
print(f"sklearn准确率:  {acc_sk:.15f}")
print(f"数据划分是否一致: {same_split}")
print(f"预测结果是否一致: {same_pred}")
print(f"准确率差值: {abs(acc_my - acc_sk):.15f}")
