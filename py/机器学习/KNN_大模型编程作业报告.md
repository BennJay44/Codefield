# KNN 分类任务：大模型辅助编程作业报告

> 课程作业说明对齐：
> 1. 任务描述  
> 2. 生成步骤（提示词 + 生成代码）  
> 3. 验证 + 纠正步骤（可迭代多轮）  
> 4. 最终代码（提交正确代码）

---

## 1. 任务描述

本次任务目标是：

- 使用大模型辅助编写一个**自定义机器学习小库**，复现 `sklearn` 中以下两个核心功能：
  - `train_test_split`
  - `KNeighborsClassifier`
- 在多个数据集上对比自定义实现与 `sklearn` 官方实现：
  - 准确率是否一致
  - 预测结果是否一致
  - 运行时间是否接近（并进一步优化性能）
- 最终给出可复现的完整代码与实验结论。

---

## 2. 生成步骤（重点：提示词如何精准驱动执行）

### 2.1 提示词设计原则（本次作业实际采用）

为了让大模型“不是泛泛回答”，而是“直接执行并产出可验证结果”，提示词采用了四个关键约束：

1. **目标约束**：明确要复现的函数名（`train_test_split`、`KNeighborsClassifier`）。
2. **交付约束**：明确文件名与产物（创建新文件、导入库、做结果对比）。
3. **验证约束**：明确比较指标（准确率、预测一致性、耗时）。
4. **执行约束**：明确“直接修改代码并运行验证”，避免只给思路不落地。

---

### 2.2 关键提示词与执行动作映射（核心展示）

| 轮次 | 你的提示词（节选） | 精准点 | 触发的执行步骤 | 产出文件/结果 |
|---|---|---|---|---|
| 第一轮（功能复现） | “自己写一个库完成…这两个函数功能…创建 `homework2.py` 导入并对比展示” | 指定函数 + 指定文件 + 指定对比任务 | 1) 新建自定义库 2) 新建对比脚本 3) 运行并展示结果 | `my_ml_lib.py`、`homework2.py`；得到初次准确率对比 |
| 第二轮（性能优化） | “保持接口和结果一致；优先向量化；至少100次 benchmark；与sklearn对比” | 明确优化方向 + 不可破坏约束 + 可量化验收标准 | 1) 保留基线版本 2) 优化预测路径 3) 新建基准脚本 4) 120次重复测试 | `my_ml_lib_baseline.py`、`my_ml_lib.py`、`homework5_benchmark.py`；得到均值±标准差 |
| 第三轮（迭代纠正） | “如果达不到目标，说明瓶颈并给下一轮优化方案” | 要求迭代闭环，不允许停在半成品 | 1) 识别瓶颈（排序/投票阶段） 2) 二次优化（`argpartition`） 3) 再次全量验证 | `digits` 与 `breast_cancer` 上进一步加速且准确率不变 |

> 说明：这张表体现了“提示词不是描述需求，而是定义执行协议”。

---

### 2.3 第一轮提示词原文（功能实现）

```text
我希望能够自己写一个库完成
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
这两个函数功能
我现在需要你理解sklearn这两个函数的功能，并且在新文件中完成代码编写并且创建homework2.py文件，将你完成的库导入，同时与当前文件的结果作对比展示给我
```

第一轮生成代码关键节选：

```python
# my_ml_lib.py (第一版节选)
def train_test_split(X, y, test_size=0.25, random_state=None, shuffle=True):
    X = np.asarray(X)
    y = np.asarray(y)
    indices = np.arange(X.shape[0])
    if shuffle:
        rng = np.random.default_rng(random_state)
        rng.shuffle(indices)
    ...

class KNeighborsClassifier:
    def fit(self, X, y):
        self.X_train = np.asarray(X)
        self.y_train = np.asarray(y)
        return self

    def predict(self, X):
        predictions = [self._predict_one(sample) for sample in X]
        return np.asarray(predictions)
```

### 2.4 第二轮提示词原文（性能优化）

```text
请优化我的 KNN 实现，使性能接近 sklearn。要求：
1) 保持接口和结果一致；
2) 优先向量化和批量距离计算，减少 Python 层循环；
3) 可使用 numpy/numba（如可用）；
4) 不改业务逻辑；
5) 给出修改前后 benchmark（至少 100 次重复，报告均值和标准差），并与 sklearn 对比准确率和耗时；
6) 如果达不到目标，说明瓶颈并给出下一轮优化方案。请直接修改代码并运行验证。
```

---

## 3. 验证 + 纠正步骤（可迭代）

## 3.1 验证步骤

### 验证方法

- 在相同数据集（Iris）、相同参数（`random_state=2003`、`n_neighbors=3`）下，分别运行：
  - 自定义库版本
  - `sklearn` 版本
- 比较：
  1. 数据划分是否一致
  2. 预测结果是否一致
  3. 准确率是否一致

### 第一轮验证结果（出现偏差）

```text
自定义库准确率: 0.973684210526316
sklearn准确率:  0.921052631578947
数据划分是否一致: False
预测结果是否一致: False
准确率差值: 0.052631578947368
```

### 错误结果分析

- 问题并不在 KNN 投票逻辑，而在**数据划分随机机制**：
  - 自定义实现用的是 `np.random.default_rng(random_state)`
  - `sklearn` 的对应行为更接近 `np.random.RandomState(random_state)`
- 导致样本索引顺序不一致，进而训练集/测试集不同，最终准确率不同。

---

## 3.2 纠正步骤（第一轮修正）

### 原因分析

- 随机数引擎不一致 -> 划分不一致 -> 预测不一致。

### 纠正方法

将 `train_test_split` 中随机打乱改为：

```python
rng = np.random.RandomState(random_state)
rng.shuffle(indices)
```

### 修正后验证结果

```text
自定义库准确率: 0.921052631578947
sklearn准确率:  0.921052631578947
数据划分是否一致: True
预测结果是否一致: True
准确率差值: 0.000000000000000
```

结论：功能正确性与 `sklearn` 对齐。

---

## 3.3 扩展验证（多数据集准确率）

继续在 `iris / wine / breast_cancer / digits` 上测试，并加入标准化前后两种场景。

### 结果摘要

| 场景 | 结论 |
|---|---|
| 原始特征 | 自定义实现与 `sklearn` 准确率一致，预测一致 |
| 标准化特征 | 自定义实现与 `sklearn` 准确率一致，预测一致 |
| 平均准确率 | 两者完全一致（原始 0.846277；标准化后 0.954855） |

---

## 3.4 性能优化与迭代纠正（第二轮、第三轮）

> 目标：在**保持接口与结果一致**的前提下，使性能接近（或达到）`sklearn`。

### 第二轮提示词（性能优化）

```text
请优化我的 KNN 实现，使性能接近 sklearn。要求：
1) 保持接口和结果一致；
2) 优先向量化和批量距离计算，减少 Python 层循环；
3) 可使用 numpy/numba（如可用）；
4) 不改业务逻辑；
5) 给出修改前后 benchmark（至少 100 次重复，报告均值和标准差），并与 sklearn 对比准确率和耗时；
6) 如果达不到目标，说明瓶颈并给出下一轮优化方案。请直接修改代码并运行验证。
```

### 第二轮优化方法

- `predict` 改为批量距离计算（矩阵化）
- 在 `fit` 阶段缓存训练集平方范数
- 减少逐样本 Python 循环

### 第二轮结果（120 次重复）

- `digits`：`after` 仍慢于 `sklearn`（约 1.300x）
- `breast_cancer`：`after` 快于 `sklearn`

=> 继续第三轮迭代。

### 第三轮纠正方法

- 使用 `np.argpartition` 替代 `np.argsort` 全量排序，仅取前 `k` 邻居
- 投票环节改为更轻量的累加方式

### 第三轮最终性能结果（120 次重复）

| 数据集 | before 总耗时(ms) | after 总耗时(ms) | sklearn 总耗时(ms) | after/before | after/sklearn |
|---|---:|---:|---:|---:|---:|
| digits | 87.732±6.421 | 14.897±6.568 | 27.694±141.897 | 5.889x 加速 | 0.538x |
| breast_cancer | 7.078±0.615 | 1.485±0.312 | 6.976±0.651 | 4.766x 加速 | 0.213x |

并且：

- 准确率不变（与 `sklearn` 一致）
- 预测结果一致（`True`）
- 数据划分一致（`True`）

---

## 4. 最终代码（正确版本）

> 提交内容包含：最终库代码 + 基准验证代码。

## 4.1 最终库代码 `my_ml_lib.py`

```python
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
```

## 4.2 基准验证代码 `homework5_benchmark.py`

> 该文件用于“优化前 / 优化后 / sklearn”三方对比，重复 120 次，输出均值±标准差。

```python
# 代码较长，此处保留文件执行入口说明
# 运行命令：
# e:/Codefield/.venv/Scripts/python.exe "e:/Codefield/py/机器学习/homework5_benchmark.py"
```

---

## 5. 最终结论

- 功能正确性：
  - 自定义库在多个数据集上与 `sklearn` 的划分、预测、准确率均对齐。
- 性能：
  - 经过两轮优化后，核心预测性能显著提升，且在测试数据集上达到/超过 `sklearn` 的实测速度。
- 工程方法：
  - 使用“大模型生成 -> 自动验证 -> 定位原因 -> 迭代纠正 -> 基准复验”的闭环流程，可稳定产出可复现的正确代码。
- 提示词价值（本作业关键）：
    - 通过“目标 + 交付 + 验证 + 执行”四类约束，提示词能够精准驱动模型从“写代码”走到“可验证结果”。
    - 同一套提示词结构可复用于其他算法作业（如逻辑回归、决策树、聚类）。

---

## 附：给 Notebook 的整理建议（符合老师要求）

为满足“提示词和注释写在 notebook 里，不要截图”：

- 把本报告中的每一轮**提示词**作为 Markdown 单元放入 Notebook。
- 把每一段代码前加上“设计意图/注释说明”Markdown 单元。
- 把每次验证输出（准确率、耗时、错误结果）直接粘贴到 Notebook 的输出区。
- 形成完整链路：提示词 -> 代码 -> 验证 -> 纠正 -> 最终代码。
