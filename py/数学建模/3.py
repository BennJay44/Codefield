import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import lognorm
import matplotlib.patches as mpatches

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

# ==========================================
# 1. 参数设置与数据模拟
# ==========================================
# 设定对数正态分布参数 (模拟供应链中断时间)
s = 0.6  
scale = 40 
dist = lognorm(s, scale=scale)

# 时间轴 (天)
x = np.linspace(0, 200, 1000)
pdf = dist.pdf(x)

# 关键节点
T_buffer = 90  # 库存覆盖天数 (90天)
y_max = max(pdf)

# 计算风险指标
EDS_base = 14.2  # 场景A: 无库存
EDS_opt = 0.026  # 场景B: 有库存 (90天)

# 风险价值 (十亿美元)
Loss_base = 19.4
Loss_opt = 0.035

# ==========================================
# 2. 绘图初始化
# ==========================================
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), gridspec_kw={'height_ratios': [1.5, 1]})
plt.subplots_adjust(hspace=0.3)

# ==========================================
# 3. 子图 1: 概率分布与风险截断
# ==========================================
# 绘制概率密度曲线
ax1.plot(x, pdf, 'k-', lw=2.5, label='Probability Density of Disruption Time')

# 填充安全区域
x_safe = np.linspace(0, T_buffer, 500)
ax1.fill_between(x_safe, dist.pdf(x_safe), color='#2E8B57', alpha=0.4, label='Safe Zone (Covered by Inventory)')

# 填充风险区域
x_risk = np.linspace(T_buffer, 200, 500)
ax1.fill_between(x_risk, dist.pdf(x_risk), color='#B22222', alpha=0.5, label='Residual Risk (Tail Risk)')

# 添加垂直分割线
ax1.axvline(T_buffer, color='k', linestyle='--', lw=2, alpha=0.7)

# 添加标注
ax1.text(T_buffer - 8, y_max * 0.75, 'Inventory Buffer\n(90 Days)', 
         ha='right', va='center', fontsize=12, fontweight='bold', 
         color='#2E8B57', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
ax1.text(T_buffer + 8, y_max * 0.2, 'Critical Risk Zone', 
         ha='left', va='center', fontsize=12, fontweight='bold', 
         color='#B22222', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

# 箭头标注
ax1.annotate('Most disruptions\nabsorbed here', xy=(40, dist.pdf(40)*0.5), xytext=(15, dist.pdf(40)*1.2),
             arrowprops=dict(facecolor='black', arrowstyle='->', lw=1.5), 
             fontsize=11, bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

ax1.set_title('Supply Chain Risk Distribution & Inventory Buffer Mechanism', fontsize=15, fontweight='bold', pad=15)
ax1.set_xlabel('Supply Chain Disruption Duration (Days)', fontsize=13, fontweight='bold')
ax1.set_ylabel('Probability Density', fontsize=13, fontweight='bold')
ax1.set_xlim(0, 180)
ax1.set_ylim(0, y_max * 1.15)
ax1.legend(loc='upper right', fontsize=11, framealpha=0.95)
ax1.grid(True, linestyle=':', alpha=0.5, lw=0.8)

# ==========================================
# 4. 子图 2: 风险量化对比
# ==========================================
# 数据准备
labels = ['Scenario A:\nNo Inventory (JIT)', 'Scenario B:\nSafety Stock (90 Days)']
eds_values = [EDS_base, EDS_opt]
loss_values = [Loss_base, Loss_opt]

# 双轴柱状图
x_pos = np.arange(len(labels))
width = 0.35

ax2_left = ax2
ax2_right = ax2.twinx()

# 绘制柱子
bars1 = ax2_left.bar(x_pos - width/2, eds_values, width, 
                     label='Expected Shortage (Days/Year)', color='#4682B4', alpha=0.85, edgecolor='black', lw=1.5)
bars2 = ax2_right.bar(x_pos + width/2, loss_values, width, 
                      label='Expected Financial Loss (Billion $)', color='#CD5C5C', alpha=0.85, 
                      hatch='//', edgecolor='black', lw=1.5)

# 设置轴标签
ax2_left.set_ylabel('Expected Shortage (Days/Year)', fontsize=13, color='#4682B4', fontweight='bold')
ax2_right.set_ylabel('Expected Financial Loss (Billion $)', fontsize=13, color='#CD5C5C', fontweight='bold')
ax2_left.set_xticks(x_pos)
ax2_left.set_xticklabels(labels, fontsize=12, fontweight='bold')
ax2.set_title('Quantitative Risk Comparison', fontsize=15, fontweight='bold', pad=15)

# 在柱子上添加数值标签
def add_labels(bars, ax, color):
    for bar in bars:
        height = bar.get_height()
        if height > 1:
            label_text = f'{height:.2f}'
        else:
            label_text = f'{height:.3f}'
        ax.annotate(label_text,
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 5),
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=11, fontweight='bold', color=color)

add_labels(bars1, ax2_left, '#4682B4')
add_labels(bars2, ax2_right, '#CD5C5C')

# 调整Y轴范围
ax2_left.set_ylim(0, max(eds_values) * 1.3)
ax2_right.set_ylim(0, max(loss_values) * 1.3)

# 合并图例
lines, labels_l = ax2_left.get_legend_handles_labels()
lines2, labels_2 = ax2_right.get_legend_handles_labels()
ax2_left.legend(lines + lines2, labels_l + labels_2, loc='upper left', fontsize=11, framealpha=0.95)

ax2_left.grid(True, axis='y', linestyle=':', alpha=0.5, lw=0.8)

# ==========================================
# 5. 输出与显示
# ==========================================
plt.tight_layout()
plt.savefig('Supply_Chain_Risk_Analysis.png', dpi=300, bbox_inches='tight')
plt.show()

print("Chart generated and saved as 'Supply_Chain_Risk_Analysis.png'")
print(f"Scenario A - Expected shortage: {EDS_base} days/year, Expected loss: ${Loss_base} billion")
print(f"Scenario B - Expected shortage: {EDS_opt} days/year, Expected loss: ${Loss_opt} billion")
print(f"Risk reduction: {(1-EDS_opt/EDS_base)*100:.1f}%")
