import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Setup plotting style (optional)
sns.set_theme(style="whitegrid")
# plt.rcParams['font.sans-serif'] = ['SimHei'] # For Chinese labels display
plt.rcParams['axes.unicode_minus'] = False # Display minus sign correctly

# ==========================================
# 1. Model Parameters Definition
# ==========================================

# Demand Side
M_TOTAL = 100e6         # Total material demand (tons)
M_TOTAL_KG = M_TOTAL * 1000

# Supply Side: Space Elevator (SE)
R_SE_YEAR = 537000      # Annual system capacity (tons/year, 3 Galaxy Ports)
C_SE_KG = 250           # SE unit operating cost ($/kg)

# Supply Side: Traditional Rocket
N_SITES = 10            # Number of global launch sites
C_ROCKET_KG = 65000     # Rocket unit launch cost ($/kg, including high Delta-V premium)
PAYLOAD_ROCKET = 125    # Average rocket payload (tons)
TURNAROUND_LIMIT = 7.0  # Physical limit launch frequency (launches/day/site)

# Economic and Strategic Parameters
R_DISCOUNT = 0.03       # Social discount rate (3%, OMB A-94 standard)
LAMBDA_TIME = 3.5e13    # Time shadow price ($35 Trillion/Year, strategic opportunity cost)

# Risk Control Parameters
F_SAFE = 3.0            # Engineering safety threshold (launches/day/site)
LAMBDA_RISK = 1e16      # Risk penalty coefficient (100 quadrillion, simulating system collapse cost)

# ==========================================
# 2. Core Functions Definition
# ==========================================

def get_logistics_plan(T):
    """
    Calculate capacity allocation based on construction period T
    Returns: (elevator_mass_kg, rocket_mass_kg, total_rocket_launches)
    """
    if T <= 0: return 0, M_TOTAL_KG, 99e9
    
    # Strategy: Elevator always runs at full capacity (Base Load)
    mass_se_tons = min(M_TOTAL, R_SE_YEAR * T)
    mass_rocket_tons = max(0, M_TOTAL - mass_se_tons)
    
    return mass_se_tons * 1000, mass_rocket_tons * 1000

def get_launch_frequency(T, mass_rocket_kg):
    """
    Calculate average daily launch frequency per site
    """
    if T <= 0: return 999
    
    # Total number of launches
    num_launches = mass_rocket_kg / 1000 / PAYLOAD_ROCKET
    
    # Frequency f = total launches / (sites * days)
    f = num_launches / (N_SITES * T * 365)
    return f

def calculate_npv_cost(T, mass_se_kg, mass_rocket_kg):
    """
    Calculate Financial Net Present Value (NPV)
    Assumes costs are evenly distributed over T years
    """
    if T <= 0: return 1e20
    
    total_nominal_cost = (mass_se_kg * C_SE_KG) + (mass_rocket_kg * C_ROCKET_KG)
    annual_spending = total_nominal_cost / T
    
    # Discrete discount formula: NPV = A * [1 - (1+r)^-T] / r
    npv = annual_spending * (1 - (1 + R_DISCOUNT)**(-T)) / R_DISCOUNT
    return npv

def risk_penalty_function(f):
    """
    Nonlinear Risk Penalty (Barrier Function)
    """
    if f <= F_SAFE:
        return 0
    else:
        # Quadratic penalty, simulating exponential congestion risk beyond safety threshold
        return LAMBDA_RISK * ((f - F_SAFE) ** 2)

def total_objective_function(T):
    """
    Total Objective Function Z(T)
    """
    # 1. Calculate physical quantities
    m_se, m_rocket = get_logistics_plan(T)
    f = get_launch_frequency(T, m_rocket)
    
    # 2. Calculate component costs
    c_financial = calculate_npv_cost(T, m_se, m_rocket)
    c_strategic = LAMBDA_TIME * T
    c_risk = risk_penalty_function(f)
    
    # 3. Physical constraint penalty (if f exceeds limit of 7 launches/day, becomes infinite)
    if f > TURNAROUND_LIMIT:
        c_risk += 1e20
        
    return c_financial + c_strategic + c_risk, c_financial, c_strategic, c_risk

# ==========================================
# 3. Execution and Visualization
# ==========================================

# Generate T scanning range (10 years to 120 years)
T_range = np.linspace(10, 120, 200)

results = {
    'T': [], 'Z': [], 
    'Cost_Fin': [], 'Cost_Time': [], 'Cost_Risk': [],
    'Freq': []
}

for t in T_range:
    z, c_fin, c_time, c_risk = total_objective_function(t)
    m_se, m_rocket = get_logistics_plan(t)
    f = get_launch_frequency(t, m_rocket)
    
    results['T'].append(t)
    results['Z'].append(z)
    results['Cost_Fin'].append(c_fin)
    results['Cost_Time'].append(c_time)
    results['Cost_Risk'].append(c_risk)
    results['Freq'].append(f)

# Convert to Numpy arrays for easier calculation
Z_arr = np.array(results['Z'])
T_arr = np.array(results['T'])

# Find optimal solution
min_idx = np.argmin(Z_arr)
best_T = T_arr[min_idx]
best_Z = Z_arr[min_idx]
best_f = results['Freq'][min_idx]

print(f"Optimal Construction Time (T*): {best_T:.2f} Years")
print(f"Minimum Total Objective (Z*): ${best_Z:.2e}")
print(f"Launch Frequency at T*: {best_f:.2f} launches/day/site")

# --- Plotting ---
fig, ax1 = plt.subplots(figsize=(12, 7))

# Plot cost curves (left axis)
# Convert to "Peta-Dollars" (quadrillion USD, 1e15) for better display
Scale = 1e15
ax1.plot(T_arr, np.array(results['Cost_Fin'])/Scale, label='Financial NPV', color='tab:blue', linestyle='--')
ax1.plot(T_arr, np.array(results['Cost_Time'])/Scale, label='Strategic Opportunity Cost', color='tab:orange', linestyle='--')
ax1.plot(T_arr, np.array(results['Cost_Risk'])/Scale, label='Engineering Risk Penalty', color='tab:red', linestyle='-.')
ax1.plot(T_arr, Z_arr/Scale, label='Total Objective Function Z(T)', color='black', linewidth=2.5)

ax1.set_xlabel('Construction Period T (Years)', fontsize=12)
ax1.set_ylabel('Cost Value (Quadrillion USD $10^{15}$)', fontsize=12)
ax1.set_ylim(0, 15) # Limit Y-axis range for better observation

# Plot optimal solution vertical line
ax1.axvline(best_T, color='green', linestyle=':', linewidth=2, label=f'Optimal T={best_T:.1f} years')

# Add dual axis for launch frequency (right axis)
ax2 = ax1.twinx()
ax2.plot(T_arr, results['Freq'], color='grey', alpha=0.3, linewidth=1, label='Launch Frequency')
ax2.set_ylabel('Launch Frequency per Site (launches/day)', color='grey', fontsize=12)
ax2.tick_params(axis='y', labelcolor='grey')
ax2.set_ylim(0, 8)

# Add title
plt.title(f'Earth-Moon Logistics Multi-Objective Optimization: Optimal Period T={best_T:.1f} years', fontsize=14)
lines, labels = ax1.get_legend_handles_labels()
ax1.legend(lines, labels, loc='upper center', bbox_to_anchor=(0.5, -0.1), ncol=4, fontsize=10)

plt.tight_layout()
plt.show()