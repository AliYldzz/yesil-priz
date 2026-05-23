import pandas as pd
import numpy as np
import sys
sys.path.append('.')
from data.epias_client import get_epias_data
from core.algorithm import calculate_best_schedule

df, _, _ = get_epias_data()

for h in range(24):
    for dur in [1, 4, 8]:
        try:
            res = calculate_best_schedule(df, current_hour=h, charge_duration=dur, capacity_kwh=60)
            if pd.isna(res['savings_tl']) or pd.isna(res['carbon_savings_kg']):
                print(f"NaN ERROR at hour {h}, dur {dur}")
        except Exception as e:
            print(f"CRASH at hour {h}, dur {dur}: {e}")

print("Simulation finished.")
