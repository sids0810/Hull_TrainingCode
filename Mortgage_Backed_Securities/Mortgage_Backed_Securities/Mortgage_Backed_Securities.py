from assets import LoanPool
from liabilities import Tranche
from engine import CapitalStructureGenerator
from engine import WaterfallEngine
import matplotlib.pyplot as plt

def plot_securitization_dashboard(pool, bond_stack):
    num_tranches = len(bond_stack)
    total_plots = num_tranches + 1 # +1 for the Asset Pool at the top
    
    # Dynamically scale the figure height based on how many tranches we have
    fig, axs = plt.subplots(total_plots, 1, figsize=(12, 3 * total_plots))
    fig.suptitle('RMBS Securitization Waterfall Analytics', fontsize=18, fontweight='bold', y=0.98)

    # --- PLOT 1: The Macro Asset Pool ---
    axs[0].plot(pool.historical_balance, label="Total Pool Balance", color='black', linewidth=2.5)
    axs[0].set_title(f"Asset Pool Amortization (WAC: {pool.wac*100}% | CDR: {pool.cdr*100}%)", fontsize=12, fontweight='bold')
    axs[0].set_ylabel("Balance ($)")
    axs[0].grid(True, linestyle='--', alpha=0.6)
    axs[0].legend(loc="upper right")
    axs[0].fill_between(range(len(pool.historical_balance)), pool.historical_balance, color='gray', alpha=0.1)

    # --- PLOTS 2+: The Liability Tranches ---
    # Assign specific colors to iterate through
    colors = ['#1f77b4', '#2ca02c', '#d62728', '#9467bd', '#ff7f0e']
    
    for idx, tranche in enumerate(bond_stack):
        ax = axs[idx + 1] # Offset by 1 because axs[0] is the pool
        color = colors[idx % len(colors)]
        
        ax.plot(
            tranche.historical_balance, 
            label=f"Coupon: {tranche.rate*100}%", 
            color=color,
            linewidth=2.5
        )
        ax.set_title(f"Tranche Amortization: {tranche.name}", fontsize=12, fontweight='bold')
        ax.set_ylabel("Balance ($)")
        ax.grid(True, linestyle='--', alpha=0.6)
        ax.legend(loc="upper right")
        
        # Add a light fill under the curve for a premium "Bloomberg terminal" feel
        ax.fill_between(range(len(tranche.historical_balance)), tranche.historical_balance, color=color, alpha=0.15)

    # Only add the X-axis label to the very bottom chart to keep it clean
    axs[-1].set_xlabel("Months (Term)", fontsize=12, fontweight='bold')

    # Adjust spacing so the titles don't overlap
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.show()

if __name__ == "__main__":

    test_pool = LoanPool(100000000, 0.08, 360, 0.005, 1)

    test_pool.amortize_pool()

    structure = CapitalStructureGenerator(test_pool.initial_balance, 0.03)

    bond_stack = structure.generate_tranches()

    run_engine = WaterfallEngine(bond_stack)

    run_engine.run_waterfall(test_pool)

    for i in bond_stack:
        print(f"Name: {i.get_name()} | Current Balance: {round(i.current_balance,2)}")

    plot_securitization_dashboard(test_pool, bond_stack)