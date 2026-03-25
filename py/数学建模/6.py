import numpy as np
import matplotlib.pyplot as plt

# ==========================================
# 1. 定义数据 (Data Setup)
# ==========================================
# 变量名称 (英文标签更适合学术论文图表)
variables = [
    'Water Recovery Rate ($\\eta$)', 
    'Hardware Wear Rate ($\\gamma$)', 
    'Strategic Time Weight ($\\lambda_{Time}$)',
    'Fuel Mix Ratio ($\\beta$)',
    'Safety Stock Buffer ($T_{buffer}$)'
]

# 弹性指数 (Sensitivity Index / Elasticity)
# 数值基于 Task 3 和 Task 4 的模型公式计算推导
elasticity_indices = [-31.60, 0.85, 0.55, 0.42, 0.19]

# 颜色映射：绝对值越大颜色越深
# 红色代表高敏感(High Sensitivity)，蓝色/绿色代表低敏感(Robust)
colors = ['#B22222', '#CD5C5C', '#4682B4', '#5F9EA0', '#2E8B57']

# ==========================================
# 2. 绘图 (Plotting Tornado Chart)
# ==========================================
# 设置学术风格字体
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']

fig, ax = plt.subplots(figsize=(10, 6))

# 绘制水平条形图
y_pos = np.arange(len(variables))
bars = ax.barh(y_pos, elasticity_indices, align='center', color=colors, alpha=0.9, edgecolor='black', height=0.6)

# ==========================================
# 3. 格式化与装饰 (Formatting)
# ==========================================
# 设置 Y 轴标签
ax.set_yticks(y_pos)
ax.set_yticklabels(variables, fontsize=12, fontweight='bold')
ax.invert_yaxis()  # 让最重要的变量排在最上面

# 设置 X 轴标签和标题
ax.set_xlabel('Sensitivity Index (Elasticity) $S(Z, x) = \\frac{\\partial Z}{\\partial x} \\cdot \\frac{x}{Z}$', fontsize=12, fontweight='bold')
ax.set_title('Fig 5-1: Sensitivity Analysis Ranking (Tornado Plot)', fontsize=14, fontweight='bold', pad=20)

# 添加垂直零线
ax.axvline(x=0, color='black', linestyle='-', linewidth=1.2)

# 添加背景网格
ax.grid(True, axis='x', linestyle='--', alpha=0.5)

# 在条形图旁添加具体数值标签
for bar, value in zip(bars, elasticity_indices):
    width = bar.get_width()
    # 根据正负值调整标签位置，确保不遮挡
    label_x_pos = width + 0.5 if width > 0 else width - 2.8
    
    ax.text(label_x_pos, bar.get_y() + bar.get_height()/2, 
            f'{value:.2f}', 
            va='center', fontsize=11, fontweight='bold', color='black')

# 添加洞察注释 (Insight Annotations)
# 注释 1: 关键奇点
ax.annotate('Critical Singularity:\nECLSS Efficiency', 
            xy=(-31.60, 0), 
            xytext=(-22, 1.5),
            arrowprops=dict(facecolor='black', arrowstyle='->', connectionstyle="arc3,rad=0.2"),
            fontsize=11, fontweight='bold', 
            bbox=dict(boxstyle="round,pad=0.3", fc="#FFE4E1", ec="#B22222"))

# 注释 2: 稳定区域
ax.annotate('Robust Region:\nInventory & Strategy', 
            xy=(0.19, 4), 
            xytext=(5, 3.5),
            arrowprops=dict(facecolor='black', arrowstyle='->', connectionstyle="arc3,rad=-0.2"),
            fontsize=11, fontweight='bold', 
            bbox=dict(boxstyle="round,pad=0.3", fc="#E0FFFF", ec="#4682B4"))

plt.tight_layout()
plt.show()