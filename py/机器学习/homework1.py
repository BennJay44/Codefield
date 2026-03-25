from sklearn import datasets
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score


# 1) 读取鸢尾花数据集（Iris）
iris = datasets.load_iris()

# 2) 提取特征矩阵 X 和标签向量 y
# X: 每一行是一条样本，每一列是一个特征
# y: 每个样本对应的类别标签（0/1/2）
X = iris.data
y = iris.target

# 3) 划分训练集和测试集
# random_state 固定后，每次运行划分结果一致，便于复现
X_train, X_test, y_train, y_test = train_test_split(X, y, random_state=2003)

# 4) 构建 KNN 分类器
# n_neighbors=3 表示“看最近的 3 个邻居来投票决定类别”
clf = KNeighborsClassifier(n_neighbors=3)

# 5) 用训练集训练模型
clf.fit(X_train, y_train)

# 6) 在测试集上进行预测并计算准确率
y_pred = clf.predict(X_test)
acc = accuracy_score(y_test, y_pred)

print("模型准确率:", acc)

