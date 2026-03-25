import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# === 1. 数据模拟基于文本模型 ===
# 定义 beta 范围 (0 到 1)
beta = np.linspace(0, 1, 200)

# 模拟技术成本 (线性增长)
# C_Tech = C_base * (1 + beta * delta)
# 为了可视化，我们简化系数，重点展示趋势
c_tech_norm = 1.0 + 0.5 * beta  # 假设基础成本为1，最大溢价到1.5

# 模拟环境成本 (二次方惩罚)
# C_Env ∝ (E_total / E_safe)^2，而 E_total ∝ (1 - beta)
# 因此 C_Env ∝ (1 - beta)^2
# 为了可视化平衡，我们设定一个初始的高环境成本系数
c_env_norm = 2.5 * (1 - beta)**2

# 计算总成本 (用于寻找最优点的示意位置)
total_cost = c_tech_norm + c_env_norm
min_idx = np.argmin(total_cost)
beta_opt = beta[min_idx]
c_tech_opt = c_tech_norm[min_idx]
c_env_opt = c_env_norm[min_idx]


# === 2. Matplotlib 3D 绘图 ===
fig = plt.figure(figsize=(12, 9))
ax = fig.add_subplot(111, projection='3d')

# 设置视角 (Isometric view 以便看清三个轴)
ax.view_init(elev=25, azim=-45)

# --- 绘制主曲线 ---
# 使用 coolwarm 颜色映射来表示 beta 的进程
scatter = ax.scatter(beta, c_tech_norm, c_env_norm, c=beta, cmap='coolwarm', s=10, label='Trade-off Trajectory')
# 也可以画成线
ax.plot3D(beta, c_tech_norm, c_env_norm, 'gray', linewidth=1, alpha=0.5)

# --- 绘制平面投影 (关键部分) ---
# 投影到 XY 平面 (Z = 最小值)
ax.plot(beta, c_tech_norm, zs=0, zdir='z', color='blue', alpha=0.3, linestyle='--')
# 投影到 XZ 平面 (Y = 最大值)
ax.plot(beta, c_env_norm, zs=np.max(c_tech_norm)*1.1, zdir='y', color='red', alpha=0.3, linestyle='--')
# 投影到 YZ 平面 (X = 最小值)
ax.plot(c_tech_norm, c_env_norm, zs=0, zdir='x', color='green', alpha=0.3, linestyle='--')

# --- 标记最优点 (示意 beta=0.58) ---
ax.scatter([beta_opt], [c_tech_opt], [c_env_opt], color='black', s=100, marker='*', label=f'Optimal Point (β≈{beta_opt:.2f})')
# 画出最优点的垂线辅助观看
ax.plot([beta_opt, beta_opt], [c_tech_opt, c_tech_opt], [0, c_env_opt], 'k--', alpha=0.4) # 垂线到面
ax.plot([beta_opt, beta_opt], [0, c_tech_opt], [c_env_opt, c_env_opt], 'k--', alpha=0.4)

# --- 坐标轴设置 ---
ax.set_xlabel('Decision Variable: LH2 Ratio (β)', fontsize=12, labelpad=10, color='darkblue')
ax.set_ylabel('Technical Cost (Linear)', fontsize=12, labelpad=10, color='darkred')
ax.set_zlabel('Environmental Cost (Quadratic)', fontsize=12, labelpad=10, color='darkgreen')

# 设置坐标轴范围，留点边距让投影不重叠
ax.set_xlim(0, 1.0)
ax.set_ylim(1.0, np.max(c_tech_norm)*1.1)
ax.set_zlim(0, np.max(c_env_norm)*1.1)

# 添加颜色条说明 beta
cbar = fig.colorbar(scatter, ax=ax, shrink=0.6, aspect=20, pad=0.1)
cbar.set_label('LH2 Proportion (β)')

plt.title('3D Trajectory of Hybrid Fuel Strategy Cost Trade-off', fontsize=14, pad=20)
plt.legend(loc='upper left')
plt.tight_layout()
plt.subplots_adjust(top=0.92)
plt.show()