import pandas as pd

def calculate_best_schedule(df_market, current_hour, charge_duration, capacity_kwh):
    best_start = 0
    best_score = -float('inf')
    
    df_calc = df_market.copy()
    max_price = df_calc["Fiyat (TL/MWh)"].max()
    if max_price == 0: max_price = 1
    df_calc["Score"] = df_calc["Yenilenebilir_Oran"] - (df_calc["Fiyat (TL/MWh)"] / max_price * 100)
    
    valid_hours = len(df_calc)
    
    # Sadece şu anki saat ve sonrasını tara (Geçmiş saatleri önermemesi için)
    search_start = current_hour
    if search_start >= valid_hours:
        search_start = valid_hours - 1
        
    best_start = search_start
    best_score = -float('inf')

    # Gece yarısına taşan şarj sürelerinde pandas out-of-bounds hatası vermez, kalan saatlerin ortalamasını alır.
    for i in range(search_start, valid_hours):
        window_score = df_calc["Score"].iloc[i:i+charge_duration].mean()
        if window_score > best_score:
            best_score = window_score
            best_start = i
            
    best_time_str = df_calc.iloc[best_start]["Saat"]
    
    # Eğer önerilen saat tam olarak bulunduğumuz saatse, kullanıcıya "Hemen Şimdi" olarak göster
    if best_start == current_hour:
        best_time_str = f"Hemen Şimdi ({best_time_str})"
    
    # En kötü saat penceresini bul (puant tarifeye göre önlenen kaybı hesaplamak için)
    worst_start = 0
    worst_score = float('inf')
    for i in range(0, valid_hours):
        window_score = df_calc["Score"].iloc[i:i+charge_duration].mean()
        if window_score < worst_score:
            worst_score = window_score
            worst_start = i

    worst_cost = df_calc.iloc[worst_start:min(worst_start+charge_duration, valid_hours)]["Fiyat (TL/MWh)"].mean() * (capacity_kwh / 1000)
    worst_fossil_kwh = capacity_kwh * (df_calc.iloc[worst_start:min(worst_start+charge_duration, valid_hours)]["Fosil_Oran"].mean() / 100)
    worst_carbon = worst_fossil_kwh * 0.5

    current_cost = df_calc.iloc[current_hour:min(current_hour+charge_duration, valid_hours)]["Fiyat (TL/MWh)"].mean() * (capacity_kwh / 1000)
    best_cost = df_calc.iloc[best_start:min(best_start+charge_duration, valid_hours)]["Fiyat (TL/MWh)"].mean() * (capacity_kwh / 1000)
    
    current_fossil_kwh = capacity_kwh * (df_calc.iloc[current_hour:min(current_hour+charge_duration, valid_hours)]["Fosil_Oran"].mean() / 100)
    best_fossil_kwh = capacity_kwh * (df_calc.iloc[best_start:min(best_start+charge_duration, valid_hours)]["Fosil_Oran"].mean() / 100)
    
    # Dinamik olarak tasarruf veya önlenen kaybı belirle (Zarar önleme psikolojisi)
    is_best_now = (best_start == current_hour)
    if is_best_now:
        # Şu an en iyi saatteyiz, en kötü puant saatlerine göre önlenen kaybı göster
        savings_tl = worst_cost - best_cost
        carbon_savings_kg = (worst_fossil_kwh - best_fossil_kwh) * 0.5
    else:
        # İleride daha iyi saat var, erteleyerek edilecek tasarrufu göster
        savings_tl = current_cost - best_cost
        carbon_savings_kg = (current_fossil_kwh - best_fossil_kwh) * 0.5
        
    # Enforce non-negative values for savings to avoid negative values in UI and accumulation
    savings_tl = max(0.0, savings_tl)
    carbon_savings_kg = max(0.0, carbon_savings_kg)
        
    return {
        "best_start_idx": best_start,
        "best_time_str": best_time_str,
        "savings_tl": savings_tl,
        "carbon_savings_kg": carbon_savings_kg,
        "current_cost_tl": current_cost,
        "best_cost_tl": best_cost,
        "current_carbon_kg": current_fossil_kwh * 0.5,
        "best_carbon_kg": best_fossil_kwh * 0.5,
        "worst_cost_tl": worst_cost,
        "worst_carbon_kg": worst_carbon,
        "is_best_now": is_best_now
    }

