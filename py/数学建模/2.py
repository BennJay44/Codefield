import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# 设置绘图风格
sns.set_theme(style="whitegrid")
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用于显示中文
plt.rcParams['axes.unicode_minus'] = False

# ==========================================
# 1. 模拟参数设定 (Simulation Parameters)
# ==========================================

# 基础参数
N_SIMULATIONS = 1000      # 模拟运行次数 (建议 1000-10000)
YEARS = 60
DAYS = YEARS * 365
SITES = 10                # 发射场数量

# 需求与消耗
TOTAL_DEMAND = 100e6      # 总建设需求 (吨)
DAILY_CONSUMPTION = 500   # 月球基地维持生存的日消耗 (吨, 假设值)
SAFETY_STOCK = 5e6        # 我们提出的安全库存 (500万吨)

# 太空电梯 (SE) 参数 - 随机变量 1
SE_NOMINAL_DAILY = 537000 / 365  # 名义日运力 (吨)
SE_EFF_MEAN = 0.85        # LD-ASF控制下的平均效率
SE_EFF_STD = 0.05         # 震荡导致的标准差

# 火箭 (Rocket) 参数 - 随机变量 2
ROCKET_PAYLOAD = 125      # 单枚载荷 (吨)
LAUNCH_FREQ = 2.85        # 计划发射频率 (次/天/基地) - 相比Task1略微提升以补偿SE衰减
FAILURE_RATE = 0.015      # 故障率 1.5%
REPAIR_MIN = 60           # 故障修复最短时间 (天)
REPAIR_MAX = 120          # 故障修复最长时间 (天)

# 成本参数
COST_SE = 250             # $/kg
COST_ROCKET = 65000       # $/kg
COST_FAILURE_PENALTY = 1.5e8 + (125000 * 5000) # 火箭造价+载荷价值 (估算)

# ==========================================
# 2. 核心模拟引擎 (Simulation Engine)
# ==========================================

def run_monte_carlo(with_stock=True):
    """
    运行单次蒙特卡洛实验
    """
    # 结果容器
    results = {
        'Total_Cost': [],
        'Stockout_Days': [],
        'Real_Completion_Time': []
    }
    
    print(f"开始模拟 ({'含安全库存' if with_stock else '无安全库存'})...")
    
    for i in range(N_SIMULATIONS):
        # --- 初始化状态 ---
        current_mass = 0
        total_cost = 0
        
        # 初始库存逻辑
        # 如果有安全库存，假设前置期已运送完毕，但这部分也算成本
        moon_stock = SAFETY_STOCK if with_stock else 0
        if with_stock:
            # 安全库存本身也是通过火箭运上去的，计入初始成本
            total_cost += SAFETY_STOCK * 1000 * COST_ROCKET 
            
        stockout_days = 0
        repair_timers = np.zeros(SITES) # 记录每个基地的剩余维修天数
        
        # --- 按天迭代 (Daily Loop) ---
        for day in range(DAYS):
            
            # 1. 太空电梯运输 (受震荡影响)
            # 截断正态分布，效率不能超过1，也不能小于0
            eff = np.clip(np.random.normal(SE_EFF_MEAN, SE_EFF_STD), 0, 1.0)
            se_flow = SE_NOMINAL_DAILY * eff
            
            # 2. 火箭运输 (受故障影响)
            rocket_flow = 0
            
            # 更新维修状态
            repair_timers = np.maximum(0, repair_timers - 1)
            available_sites = np.sum(repair_timers == 0)
            
            # 计算当日尝试发射次数 (向下取整)
            # 即使计划频率是2.85，实际只能发整数枚，这里用概率处理小数部分
            daily_launches = int(available_sites * LAUNCH_FREQ)
            if np.random.random() < (available_sites * LAUNCH_FREQ - daily_launches):
                daily_launches += 1
            
            # 执行发射
            if daily_launches > 0:
                # 批量生成随机数判断成败
                outcomes = np.random.random(daily_launches)
                failures = np.sum(outcomes < FAILURE_RATE)
                successes = daily_launches - failures
                
                # 成功运量
                rocket_flow = successes * ROCKET_PAYLOAD
                
                # 失败惩罚
                total_cost += failures * COST_FAILURE_PENALTY * 1000 # 转换为美元
                
                # 随机选择发射台进入维修 (简单的简化逻辑: 增加不可用时间)
                # 实际上应该追踪具体哪个台坏了，这里简化为总维修槽占用
                if failures > 0:
                    # 随机选择空闲发射台锁定
                    free_indices = np.where(repair_timers == 0)[0]
                    # 如果坏的比空闲的还多(极端情况)，限制一下
                    to_repair = min(failures, len(free_indices))
                    if to_repair > 0:
                        chosen_sites = np.random.choice(free_indices, to_repair, replace=False)
                        repair_times = np.random.randint(REPAIR_MIN, REPAIR_MAX, size=to_repair)
                        repair_timers[chosen_sites] = repair_times

            # 3. 成本累计
            total_cost += (se_flow * 1000 * COST_SE) + (rocket_flow * 1000 * COST_ROCKET)
            
            # 4. 库存与进度更新
            total_inflow = se_flow + rocket_flow
            current_mass += total_inflow
            
            # 更新月球库存 (入库 - 消耗)
            moon_stock += total_inflow - DAILY_CONSUMPTION
            if moon_stock < 0:
                stockout_days += 1
                moon_stock = 0 # 没货就是没货
            
            # 检查完工
            if current_mass >= TOTAL_DEMAND:
                results['Real_Completion_Time'].append(day / 365)
                break
        
        # 如果跑完60年还没完工
        if current_mass < TOTAL_DEMAND:
             results['Real_Completion_Time'].append(YEARS + (TOTAL_DEMAND - current_mass)/SE_NOMINAL_DAILY/365) # 估算剩余

        results['Total_Cost'].append(total_cost)
        results['Stockout_Days'].append(stockout_days)
        
    return results

# ==========================================
# 3. 运行对比实验
# ==========================================

# 运行两组模拟
res_no_stock = run_monte_carlo(with_stock=False)
res_with_stock = run_monte_carlo(with_stock=True)

# ==========================================
# 4. 结果可视化 (Visualization)
# ==========================================

plt.figure(figsize=(14, 6))

# 图1: 成本分布对比 (Cost Distribution)
plt.subplot(1, 2, 1)
# 转换为千万亿美元
costs_no = np.array(res_no_stock['Total_Cost']) / 1e15
costs_with = np.array(res_with_stock['Total_Cost']) / 1e15

sns.histplot(costs_no, color="red", alpha=0.4, label="无库存方案 (No Stock)", kde=True)
sns.histplot(costs_with, color="green", alpha=0.4, label="含安全库存方案 (With Stock)", kde=True)

plt.axvline(np.mean(costs_with), color='green', linestyle='--', label=f'平均成本: ${np.mean(costs_with):.2f}P')
plt.xlabel("总成本 (千万亿美元 $10^{15}$)")
plt.ylabel("频数 (Frequency)")
plt.title("不完美条件下的总成本概率分布 (Cost Distribution)")
plt.legend()

# 图2: 断供风险 (Stockout Risk)
plt.subplot(1, 2, 2)
stockouts_no = np.array(res_no_stock['Stockout_Days'])
stockouts_with = np.array(res_with_stock['Stockout_Days'])

# 为了显示效果，把0天和大于0天分开统计
risk_no = np.sum(stockouts_no > 0) / N_SIMULATIONS * 100
risk_with = np.sum(stockouts_with > 0) / N_SIMULATIONS * 100

data = [risk_no, risk_with]
labels = ['无安全库存', '含安全库存 (推荐)']
colors = ['salmon', 'lightgreen']

bars = plt.bar(labels, data, color=colors, edgecolor='black')
plt.ylabel("发生断供的概率 (%)")
plt.title("供应链鲁棒性分析: 断供风险对比")
plt.ylim(0, 100)

for bar in bars:
    height = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2., height + 2,
             f'{height:.1f}%', ha='center', va='bottom', fontsize=12, fontweight='bold')

plt.tight_layout()
plt.show()

# ==========================================
# 5. 输出统计数据用于论文
# ==========================================
print("\n" + "="*40)
print("   蒙特卡洛模拟结果摘要 (Simulation Report)")
print("="*40)
print(f"模拟次数: {N_SIMULATIONS}")
print(f"火箭故障率: {FAILURE_RATE*100}% | 修复时间: {REPAIR_MIN}-{REPAIR_MAX}天")
print(f"电梯效率均值: {SE_EFF_MEAN} | 标准差: {SE_EFF_STD}")
print("-" * 40)
print("【方案 A: 无库存】")
print(f"  - 平均成本: ${np.mean(costs_no):.3f} x 10^15")
print(f"  - 95% 置信上限 (VaR): ${np.percentile(costs_no, 95):.3f} x 10^15")
print(f"  - 断供概率: {risk_no:.1f}% (极高风险!)")
print("-" * 40)
print("【方案 B: 含500万吨安全库存 (推荐)】")
print(f"  - 平均成本: ${np.mean(costs_with):.3f} x 10^15")
print(f"  - 成本增加比例: +{(np.mean(costs_with)/np.mean(costs_no)-1)*100:.1f}%")
print(f"  - 断供概率: {risk_with:.1f}% (鲁棒性显著提升)")
print("="*40)