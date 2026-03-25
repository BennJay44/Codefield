import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from math import pi

# ==========================================
# 1. 数据准备 (Data Preparation) - 修正版
# ==========================================
scenarios = ['Scenario A\n(SE Only)', 'Scenario B\n(Rockets Only)', 'Scenario C\n(Parallel)', 'Scenario C-Green\n(Optimal)']

# 1. 工期 (Years)
# C-Green 因液氢火箭运力低，工期略微延长至 64.2 年
duration = [186, 30, 60, 64.2] 

# 2. 总成本 (Trillion USD)
# C-Green 因液氢技术溢价，成本比 C 高 15%
cost = [25, 6500, 4410, 5070]

# 3. 平流层黑碳排放 (Million Tons) [关键修正!]
# A: 0
# B: 纯火箭 (12.0 Mt)
# C: 并行 (8.13 Mt)
# C-Green: 混合策略 (beta=0.58). 
# 计算公式: 8.13 * (1 - 0.58) = 3.41 Mt
# 结论: 虽然有排放，但低于 3.8 Mt 的红线
emissions = [0, 12.0, 8.13, 3.41] 

# 4. 综合评分 (用于雷达图)
scores = {
    'Scenario A': [10, 1, 10, 8, 9],      
    'Scenario B': [1, 10, 1, 9, 2],       
    'Scenario C': [6, 8, 4, 9, 6],        
    'Scenario C-Green': [5, 7, 9, 8, 9]   # 环境分改为9 (达标但非完美0)
}
labels_radar = ['Economic\nViability', 'Time\nEfficiency', 'Environmental\nSafety', 'Tech\nFeasibility', 'Risk\nControl']

# ==========================================
# 2. 绘图代码 (保持不变)
# ==========================================
sns.set_theme(style="whitegrid")
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman'] + plt.rcParams['font.serif']

fig = plt.figure(figsize=(16, 10))
gs = fig.add_gridspec(2, 3)

# --- A. 工期 ---
ax1 = fig.add_subplot(gs[0, 0])
colors_duration = ['#95a5a6', '#3498db', '#f1c40f', '#2ecc71']
bars1 = ax1.bar(scenarios, duration, color=colors_duration, alpha=0.8, edgecolor='black')
ax1.set_title('Construction Duration (Years)', fontsize=14, fontweight='bold')
ax1.set_ylabel('Years', fontsize=12)
ax1.grid(axis='y', linestyle='--', alpha=0.6)
for bar in bars1:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height + 2, f'{height} yr', ha='center', va='bottom', fontsize=11)

# --- B. 成本 ---
ax2 = fig.add_subplot(gs[0, 1])
colors_cost = ['#95a5a6', '#e74c3c', '#f1c40f', '#2ecc71']
bars2 = ax2.bar(scenarios, cost, color=colors_cost, alpha=0.8, edgecolor='black')
ax2.set_title('Total Cost (Trillion USD)', fontsize=14, fontweight='bold')
ax2.set_ylabel('Trillion $', fontsize=12)
ax2.grid(axis='y', linestyle='--', alpha=0.6)
for bar in bars2:
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height + 100, f'${height}T', ha='center', va='bottom', fontsize=11)

# --- C. 环境排放 (重点关注) ---
ax3 = fig.add_subplot(gs[0, 2])
colors_env = ['#2ecc71', '#e74c3c', '#e67e22', '#2ecc71']
bars3 = ax3.bar(scenarios, emissions, color=colors_env, alpha=0.8, edgecolor='black')
ax3.set_title('Stratospheric Black Carbon (Mt)', fontsize=14, fontweight='bold')
ax3.set_ylabel('Million Tons', fontsize=12)
# 绘制红线
ax3.axhline(3.8, color='red', linestyle='--', linewidth=2, label='Planetary Boundary (3.8Mt)') 
ax3.legend(loc='upper right')
ax3.grid(axis='y', linestyle='--', alpha=0.6)

for bar in bars3:
    height = bar.get_height()
    # 稍微调整文字位置
    ax3.text(bar.get_x() + bar.get_width()/2., height + 0.1, f'{height} Mt', ha='center', va='bottom', fontsize=11)

# --- D. 雷达图 ---
ax4 = fig.add_subplot(gs[1, :], polar=True)
N = len(labels_radar)
angles = [n / float(N) * 2 * pi for n in range(N)]
angles += [angles[0]]

radar_colors = {'Scenario A': '#95a5a6', 'Scenario B': '#e74c3c', 
                'Scenario C': '#f1c40f', 'Scenario C-Green': '#2ecc71'}
radar_styles = {'Scenario A': ':', 'Scenario B': '--', 
                'Scenario C': '-.', 'Scenario C-Green': '-'}

for scenario_name, data in scores.items():
    values = data
    values += [values[0]]
    ax4.plot(angles, values, linewidth=2, linestyle=radar_styles[scenario_name], 
             label=scenario_name.replace('\n', ' '), color=radar_colors[scenario_name])
    if scenario_name == 'Scenario C-Green':
        ax4.fill(angles, values, color=radar_colors[scenario_name], alpha=0.15)

ax4.set_xticks(angles[:-1])
ax4.set_xticklabels(labels_radar, fontsize=12, fontweight='bold')
ax4.set_yticks([2, 4, 6, 8, 10])
ax4.set_yticklabels(["2", "4", "6", "8", "10"], color="grey", size=10)
ax4.set_ylim(0, 10)
ax4.set_title('Comprehensive Strategic Evaluation', fontsize=16, fontweight='bold', pad=20)
ax4.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=11)

plt.tight_layout()
plt.subplots_adjust(hspace=0.4, top=0.95)
plt.savefig('scenario_comparison_corrected.png', dpi=300)
plt.show()