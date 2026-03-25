import matplotlib
import numpy as np
from scipy.optimize import differential_evolution
import matplotlib.pyplot as plt
import warnings
from scipy.stats import truncnorm

# 配置环境与基础设置
matplotlib.use('TkAgg')  # 适配桌面环境绘图
warnings.filterwarnings('ignore')  # 屏蔽优化过程中的无关警告
# 解决中文显示问题
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# ===================== 1. 基准参数（含故障随机参数） =====================
# 基础固定参数
M_TOTAL = 1e8  # 总物资需求，吨
R_SE_YEAR_IDEAL = 3 * 17.9e4  # 电梯理想年运力，吨/年
N_SITES = 10  # 火箭发射基地数量
F_SAFE = 3.0  # 单基地安全发射频率，次/天
MU_PAYLOAD = 125  # 单枚火箭有效载荷，吨
DAYS_PER_YEAR = 365  # 年运营天数

P_SE = 1e5  # 电梯单位成本，美元/吨
P_ROCKET = 1e7  # 火箭单位成本，美元/吨
LAMBDA_TIME = 3.5e13  # 战略时间成本系数，美元/年
LAMBDA_RISK = 1e16    # 风险惩罚系数，美元/单位风险
r = 0.03  # 财务贴现率

# 故障随机变量参数（核心建模依据）
# 电梯效率：截断正态分布
SE_EFF_MEAN = 0.9
SE_EFF_STD = 0.05
SE_EFF_A, SE_EFF_B = (0 - SE_EFF_MEAN) / SE_EFF_STD, (1 - SE_EFF_MEAN) / SE_EFF_STD
# 直接计算截断正态分布的理论均值，用于估算
se_eff_dist = truncnorm(a=SE_EFF_A, b=SE_EFF_B, loc=SE_EFF_MEAN, scale=SE_EFF_STD)
SE_EFF_EXPECTED_MEAN = se_eff_dist.mean()

# 火箭失败率
ROCKET_FAIL_RATE = 0.08

# 电梯故障：威布尔分布
SE_WEIBULL_BETA = 1.2
SE_WEIBULL_ETA = 3650.0
SE_REPAIR_DAYS = 15

# ===================== 2. 核心函数：理想状态 vs 故障状态 =====================
def calculate_metrics_ideal(x):
    """理想状态：无故障，确定型计算"""
    x = x[0] if isinstance(x, (np.ndarray, list)) else x
    m_se = x * M_TOTAL
    m_rocket = (1 - x) * M_TOTAL

    T_se = m_se / R_SE_YEAR_IDEAL if m_se > 0 else 0.0
    rocket_year_cap_safe = F_SAFE * N_SITES * DAYS_PER_YEAR * MU_PAYLOAD
    T_rocket = m_rocket / rocket_year_cap_safe if m_rocket > 0 else 0.0
    T = max(T_se, T_rocket)

    f_rocket = 0.0
    if T > 0 and m_rocket > 0:
        # 火箭实际运输量 / (基地数 * 年天数 * 载荷 * 总工期)
        f_rocket = m_rocket / (N_SITES * DAYS_PER_YEAR * MU_PAYLOAD * T)

    c_se = P_SE * m_se
    c_rocket = P_ROCKET * m_rocket
    total_financial = c_se + c_rocket
    discount_factor = (1 - (1 + r) ** (-T)) / (r * T) if T > 0 else 1.0
    c_financial = total_financial * discount_factor
    c_strategic = LAMBDA_TIME * T
    f_excess = max(0.0, f_rocket - F_SAFE)
    c_risk = LAMBDA_RISK * (f_excess ** 2)
    total_cost = c_financial + c_strategic + c_risk

    return {
        "电梯占比(%)": round(x * 100, 2),
        "总工期(年)": round(T, 2),
        "火箭频率(次/天/基地)": round(f_rocket, 3),
        "总广义成本(×10^14美元)": round(total_cost / 1e14, 2),
        "风险成本(×10^14美元)": round(c_risk / 1e14, 2)
    }

def simulate_fault_scenario_fast(x, seed=None):
    """
    故障状态的快速估算版本：
    放弃日度循环，直接根据统计特性估算故障带来的影响。
    """
    if seed is not None:
        np.random.seed(seed)

    x = x[0] if isinstance(x, (np.ndarray, list)) else x
    m_se_target = x * M_TOTAL
    m_rocket_target = (1 - x) * M_TOTAL

    # ---------------------- 电梯工期估算（含故障） ----------------------
    T_se_fault = 0.0
    if m_se_target > 0:
        # 1. 理想运行天数
        ideal_days_se = (m_se_target / R_SE_YEAR_IDEAL) * DAYS_PER_YEAR

        # 2. 估算效率损失：用截断正态分布的理论均值代替多次采样
        # 实际需要的理想运力 = 目标运量 / 平均效率
        effective_mass_se = m_se_target / SE_EFF_EXPECTED_MEAN
        base_days_se = (effective_mass_se / R_SE_YEAR_IDEAL) * DAYS_PER_YEAR

        # 3. 估算故障维修时间：
        # 威布尔累积危险函数 H(t) = (t/η)^β，直接给出到时间t的预期故障次数
        # 我们用泊松过程近似，故障次数 ~ Poisson(H(t))
        expected_failures = (base_days_se / SE_WEIBULL_ETA) ** SE_WEIBULL_BETA
        # 引入随机性：从泊松分布中抽样得到本次模拟的故障次数
        num_failures = np.random.poisson(expected_failures)
        repair_days = num_failures * SE_REPAIR_DAYS

        # 4. 总工期 = 基础工期 + 维修工期
        total_days_se = base_days_se + repair_days
        T_se_fault = total_days_se / DAYS_PER_YEAR

    # ---------------------- 火箭工期估算（含故障） ----------------------
    T_rocket_fault = 0.0
    if m_rocket_target > 0:
        # 1. 理想情况下需要的成功发射次数
        launches_needed = m_rocket_target / MU_PAYLOAD

        # 2. 考虑失败率，需要的总发射次数
        # 每次发射是伯努利试验，总次数服从负二项分布。用期望值近似。
        # E[发射次数] = 成功次数 / 成功率
        total_launches_expected = launches_needed / (1 - ROCKET_FAIL_RATE)

        # 3. 引入随机性：实际总发射次数可以在期望值附近波动
        # 使用正态分布近似，标准差为 sqrt(n*p*(1-p))
        std_dev = np.sqrt(total_launches_expected * ROCKET_FAIL_RATE * (1 - ROCKET_FAIL_RATE))
        total_launches_simulated = np.random.normal(total_launches_expected, std_dev)

        # 4. 计算总天数
        daily_launches = F_SAFE * N_SITES
        total_days_rocket = total_launches_simulated / daily_launches
        T_rocket_fault = total_days_rocket / DAYS_PER_YEAR

    # ---------------------- 总工期+成本计算 ----------------------
    T_fault = max(T_se_fault, T_rocket_fault)

    f_rocket_fault = 0.0
    if T_fault > 0 and m_rocket_target > 0:
        f_rocket_fault = m_rocket_target / (N_SITES * DAYS_PER_YEAR * MU_PAYLOAD * T_fault)

    c_se_fault = P_SE * m_se_target
    c_rocket_fault = P_ROCKET * m_rocket_target
    total_financial_fault = c_se_fault + c_rocket_fault
    discount_factor_fault = (1 - (1 + r) ** (-T_fault)) / (r * T_fault) if T_fault > 0 else 1.0
    c_financial_fault = total_financial_fault * discount_factor_fault
    c_strategic_fault = LAMBDA_TIME * T_fault
    f_excess_fault = max(0.0, f_rocket_fault - F_SAFE)
    c_risk_fault = LAMBDA_RISK * (f_excess_fault ** 2)
    total_cost_fault = c_financial_fault + c_strategic_fault + c_risk_fault

    return {
        "电梯占比(%)": round(x * 100, 2),
        "总工期(年)": round(T_fault, 2),
        "火箭频率(次/天/基地)": round(f_rocket_fault, 3),
        "总广义成本(×10^14美元)": round(total_cost_fault / 1e14, 2),
        "风险成本(×10^14美元)": round(c_risk_fault / 1e14, 2)
    }

# ===================== 3. 蒙特卡洛模拟：故障场景下的统计分析 =====================
def monte_carlo_simulation(optimal_x_ideal, n_simulations=1000):
    """
    蒙特卡洛模拟：基于理想最优解，重复n次故障场景模拟
    """
    T_list, total_cost_list, f_rocket_list = [], [], []

    for i in range(n_simulations):
        # 使用优化后的快速模拟函数
        fault_metrics = simulate_fault_scenario_fast(optimal_x_ideal, seed=i)
        T_list.append(fault_metrics["总工期(年)"])
        total_cost_list.append(fault_metrics["总广义成本(×10^14美元)"])
        f_rocket_list.append(fault_metrics["火箭频率(次/天/基地)"])

    T_mean, T_std, T_95 = np.mean(T_list), np.std(T_list), np.percentile(T_list, 95)
    cost_mean, cost_std, cost_95 = np.mean(total_cost_list), np.std(total_cost_list), np.percentile(total_cost_list, 95)
    f_rocket_mean = np.mean(f_rocket_list)

    return {
        "工期_均值(年)": round(T_mean, 2), "工期_标准差(年)": round(T_std, 2), "工期_95分位数(年)": round(T_95, 2),
        "成本_均值(×10^14美元)": round(cost_mean, 2), "成本_标准差(×10^14美元)": round(cost_std, 2), "成本_95分位数(×10^14美元)": round(cost_95, 2),
        "火箭频率_均值(次/天/基地)": round(f_rocket_mean, 3),
        "原始数据_工期": T_list, "原始数据_成本": total_cost_list
    }

# ===================== 4. 主流程：理想解 → 蒙特卡洛 → 对比分析 =====================
if __name__ == "__main__":
    # Step 1: 求解理想状态的最优解
    def obj_ideal(x):
        return calculate_metrics_ideal(x)["总广义成本(×10^14美元)"] * 1e14

    result_ideal = differential_evolution(obj_ideal, bounds=[(0, 1)], seed=42)
    optimal_x_ideal = result_ideal.x[0]
    ideal_metrics = calculate_metrics_ideal(optimal_x_ideal)

    print("=== 理想状态最优解 ===")
    for k, v in ideal_metrics.items():
        print(f"{k}: {v}")

    # Step 2: 蒙特卡洛模拟
    print("\n=== 开始蒙特卡洛模拟（故障场景）===")
    mc_results = monte_carlo_simulation(optimal_x_ideal, n_simulations=1000)
    print("蒙特卡洛模拟完成。")

    print("\n=== 故障场景蒙特卡洛统计结果 ===")
    for k, v in mc_results.items():
        if not k.startswith("原始数据"):
            print(f"{k}: {v}")

    # Step 3: 可视化对比 (终极无敌好看美观高端版)
    import seaborn as sns
    from matplotlib.gridspec import GridSpec

    # --- 1. 设置高级绘图风格 ---
    plt.style.use('dark_background') # 启用深色科技感背景
    plt.rcParams['font.sans-serif'] = ['Arial']
    plt.rcParams['axes.unicode_minus'] = False

    # 自定义颜色
    COLOR_IDEAL = '#FF4136'      # 红色 - 理想值
    COLOR_MEAN = '#FFDC00'       # 黄色 - 故障均值
    COLOR_DIST = '#0074D9'       # 蓝色 - 故障分布
    COLOR_TEXT = '#F2F2F2'       # 文本颜色
    COLOR_ACCENT = '#7FDBFF'     # 强调/点缀色

    # --- 2. 创建画布和复杂布局 ---
    fig = plt.figure(figsize=(18, 10), facecolor='#1E1E1E')
    gs = GridSpec(3, 2, height_ratios=[1, 4, 0.5], hspace=0.4, wspace=0.3)

    # 主标题
    fig.suptitle('Comparative Analysis of Key Metrics: Ideal vs. Fault Scenarios', fontsize=28, fontweight='bold', color=COLOR_TEXT, y=0.98)

    # --- 3. 顶部添加关键指标卡片 ---
    T_increase = (mc_results["工期_均值(年)"] - ideal_metrics["总工期(年)"]) / ideal_metrics["总工期(年)"] * 100
    cost_increase = (mc_results["成本_均值(×10^14美元)"] - ideal_metrics["总广义成本(×10^14美元)"]) / ideal_metrics["总广义成本(×10^14美元)"] * 100

    ax_card1 = fig.add_subplot(gs[0, 0])
    ax_card1.text(0.5, 0.7, 'Avg Duration Increase', ha='center', va='center', fontsize=20, color=COLOR_TEXT, alpha=0.8)
    ax_card1.text(0.5, 0.2, f'{T_increase:.1f}%', ha='center', va='center', fontsize=36, fontweight='bold', color=COLOR_ACCENT)
    ax_card1.axis('off')

    ax_card2 = fig.add_subplot(gs[0, 1])
    ax_card2.text(0.5, 0.7, 'Avg Total Cost Increase', ha='center', va='center', fontsize=20, color=COLOR_TEXT, alpha=0.8)
    ax_card2.text(0.5, 0.2, f'{cost_increase:.1f}%', ha='center', va='center', fontsize=36, fontweight='bold', color=COLOR_ACCENT)
    ax_card2.axis('off')

    # --- 4. 绘制小提琴图 ---
    # 数据准备
    fault_durations = mc_results["原始数据_工期"]
    fault_costs = mc_results["原始数据_成本"]

    # 子图1：工期小提琴图
    ax1 = fig.add_subplot(gs[1, 0])
    sns.violinplot(y=fault_durations, ax=ax1, color=COLOR_DIST, inner='quartile', cut=0)
    ax1.set_title('Duration Distribution Comparison', fontsize=18, fontweight='bold', color=COLOR_TEXT, pad=20)
    ax1.set_ylabel('Total Duration (Years)', fontsize=14, color=COLOR_TEXT)
    ax1.set_xlabel('')
    ax1.tick_params(axis='x', colors=COLOR_TEXT)
    ax1.tick_params(axis='y', colors=COLOR_TEXT)

    # 添加理想值和均值线
    ax1.axhline(ideal_metrics["总工期(年)"], color=COLOR_IDEAL, linestyle='--', linewidth=2, label=f'Ideal Duration: {ideal_metrics["总工期(年)"]} yrs')
    ax1.axhline(mc_results["工期_均值(年)"], color=COLOR_MEAN, linestyle='--', linewidth=2, label=f'Fault Avg: {mc_results["工期_均值(年)"]} yrs')
    ax1.legend(fontsize=12, facecolor='#2b2b2b', edgecolor=COLOR_TEXT)
    ax1.grid(axis='y', linestyle=':', alpha=0.4)

    # 子图2：成本小提琴图
    ax2 = fig.add_subplot(gs[1, 1])
    sns.violinplot(y=fault_costs, ax=ax2, color=COLOR_DIST, inner='quartile', cut=0)
    ax2.set_title('Total Cost Distribution Comparison', fontsize=18, fontweight='bold', color=COLOR_TEXT, pad=20)
    ax2.set_ylabel('Total Generalized Cost (×10^14 $)', fontsize=14, color=COLOR_TEXT)
    ax2.set_xlabel('')
    ax2.tick_params(axis='x', colors=COLOR_TEXT)
    ax2.tick_params(axis='y', colors=COLOR_TEXT)

    # 添加理想值和均值线
    ax2.axhline(ideal_metrics["总广义成本(×10^14美元)"], color=COLOR_IDEAL, linestyle='--', linewidth=2, label=f'Ideal Cost: {ideal_metrics["总广义成本(×10^14美元)"]} ×10^14 $')
    ax2.axhline(mc_results["成本_均值(×10^14美元)"], color=COLOR_MEAN, linestyle='--', linewidth=2, label=f'Fault Avg: {mc_results["成本_均值(×10^14美元)"]} ×10^14 $')
    ax2.legend(fontsize=12, facecolor='#2b2b2b', edgecolor=COLOR_TEXT)
    ax2.grid(axis='y', linestyle=':', alpha=0.4)

    # --- 5. 底部添加结论/注释 ---
    ax_footer = fig.add_subplot(gs[2, :])
    footer_text = (
        f'Conclusion: Considering random faults, the average project duration extends from {ideal_metrics["总工期(年)"]} to {mc_results["工期_均值(年)"]} years, '
        f'total cost from {ideal_metrics["总广义成本(×10^14美元)"]} to {mc_results["成本_均值(×10^14美元)"]} (×10^14 USD).\n'
        'Violin plots display results from 1000 Monte Carlo simulations, clearly revealing uncertainty and risks from failures.'
    )
    ax_footer.text(0.5, 0.5, footer_text, ha='center', va='center', fontsize=14, color=COLOR_TEXT, alpha=0.9, wrap=True)
    ax_footer.axis('off')

    # --- 6. 整体调整并保存 ---
    plt.tight_layout(rect=[0, 0.03, 1, 0.95]) # 调整布局以适应主标题和页脚
    plt.savefig("MCM_B_Dashboard_Pro.png", dpi=300, bbox_inches='tight', facecolor='#1E1E1E')
    plt.show()

    # Step 4: 量化故障影响程度 (这部分逻辑不变，仅用于打印确认)
    print("\n=== 故障对解决方案的影响程度 ===")
    print(f"工期平均增加：{T_increase:.1f}%")
    print(f"总成本平均增加：{cost_increase:.1f}%")
    f_rocket_diff = mc_results["火箭频率_均值(次/天/基地)"] - ideal_metrics["火箭频率(次/天/基地)"]
    print(f"火箭频率平均变化：{f_rocket_diff:.3f} 次/天/基地")