import streamlit as st
from datetime import datetime

from data.epias_client import get_epias_data
from core.algorithm import calculate_best_schedule
from ui.components import apply_custom_css, apply_grid_pulse_css, render_sustainability_score, render_sidebar, render_trend_chart

st.set_page_config(page_title="Akıllı Planlama", page_icon="📅", layout="wide")
apply_custom_css()

df_market, live_status, data_source = get_epias_data()
apply_grid_pulse_css(live_status["ren_pct"])

st.markdown("<h2 style='text-align: center;'>📅 Akıllı Şarj Planlama</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #94a3b8;'>Algoritma en düşük maliyetli ve en yüksek yenilenebilir enerji oranına sahip saati sizin için hesaplıyor.</p>", unsafe_allow_html=True)

# Mobil uygulama mantığında ayarlar (Sidebar yerine sayfa içi)
capacity_kwh, charge_duration = render_sidebar()

current_hour = datetime.now().hour
schedule = calculate_best_schedule(df_market, current_hour, charge_duration, capacity_kwh)

st.markdown(f"""
<div class="premium-card">
    <h3 style='margin-top:0; font-size: 1.5rem;'>🕒 Önerilen Şarj Saati: {schedule['best_time_str']}</h3>
    <p style='margin-bottom:0; color: #cbd5e1;'>Şarjınızı bu saate ertelerseniz şebekedeki yenilenebilir enerji yoğunluğundan maksimum faydalanacaksınız.</p>
</div>
""", unsafe_allow_html=True)

sav_tl = max(0, schedule['savings_tl'])
sav_kg = max(0, schedule['carbon_savings_kg'])

# Yıllık Projeksiyon (365 Şarj)
yearly_sav_tl = sav_tl * 365
yearly_sav_kg = sav_kg * 365

def format_tl(val):
    if val > 0 and val < 1.0:
        return f"{val*100:.1f} Kuruş"
    elif val == 0:
        return "0.00 ₺"
    return f"{val:.2f} ₺"

def format_kg(val):
    if val > 0 and val < 1.0:
        return f"{val*1000:.1f} g CO₂"
    elif val == 0:
        return "0.00 kg"
    return f"{val:.2f} kg"

str_tl = format_tl(sav_tl)
str_kg = format_kg(sav_kg)

str_yearly_tl = format_tl(yearly_sav_tl)
str_yearly_kg = format_kg(yearly_sav_kg)

lbl_tl = "Maddi Tasarruf (Tek Şarj)"
lbl_kg = "Karbon Tasarrufu (Tek Şarj)"
delta_tl = f"Yıllık: {str_yearly_tl}"
delta_kg = f"Yıllık: {str_yearly_kg}"

# 0 TL durumunu UX açısından zekice açıkla (Hackathon Kurtarıcı Yöntem 1)
if sav_tl == 0 and current_hour == schedule['best_start_idx']:
    # Kullanıcı zaten en iyi saatte, ona zarardan nasıl kurtulduğunu gösterelim.
    valid_hours = len(df_market)
    worst_cost_mwh = 0
    worst_fos_pct = 0
    for i in range(valid_hours):
        end_idx = min(i + charge_duration, valid_hours)
        if end_idx <= i: continue
        segment = df_market.iloc[i:end_idx]
        if segment["Fiyat (TL/MWh)"].mean() > worst_cost_mwh:
            worst_cost_mwh = segment["Fiyat (TL/MWh)"].mean()
        if segment["Fosil_Oran"].mean() > worst_fos_pct:
            worst_fos_pct = segment["Fosil_Oran"].mean()
            
    best_cost_tl = df_market.iloc[current_hour:min(current_hour+charge_duration, valid_hours)]["Fiyat (TL/MWh)"].mean() * (capacity_kwh / 1000)
    worst_cost_tl = worst_cost_mwh * (capacity_kwh / 1000)
    prevented_cost_tl = max(0.01, worst_cost_tl - best_cost_tl) # Asla tam 0 görünmesin diye 0.01
    
    best_fos_pct = df_market.iloc[current_hour:min(current_hour+charge_duration, valid_hours)]["Fosil_Oran"].mean()
    worst_carbon_kg = (worst_fos_pct / 100) * capacity_kwh * 0.5
    best_carbon_kg = (best_fos_pct / 100) * capacity_kwh * 0.5
    prevented_carbon_kg = max(0.001, worst_carbon_kg - best_carbon_kg)
    
    str_tl = format_tl(prevented_cost_tl)
    str_kg = format_kg(prevented_carbon_kg)
    
    lbl_tl = "Önlenen Ekstra Maliyet"
    lbl_kg = "Önlenen Karbon (Puant Kıyası)"
    delta_tl = "Akşamki zirve fiyata kıyasla!"
    delta_kg = "Fosil ağırlıklı saate kıyasla!"

col_a, col_b = st.columns(2)
col_a.metric(lbl_tl, str_tl, delta=delta_tl, delta_color="normal")
col_b.metric(lbl_kg, str_kg, delta=delta_kg, delta_color="normal")

# İsteğiniz üzerine: Eğer Önlenen Zarar gösteriliyorsa, Anlık (Reel) Tasarrufun 0 olduğu da alta not düşülsün.
if sav_tl == 0 and current_hour == schedule['best_start_idx']:
    st.markdown(f"""
        <p style='text-align: center; color: #64748b; font-size: 0.9rem; margin-top: 5px; margin-bottom: 15px;'>
        <i>(Zamanı ertelemediğiniz için şu anki anlık tasarrufunuz matematiksel olarak: <b>{format_tl(sav_tl)} / {format_kg(sav_kg)}</b>'dır.)</i>
        </p>
    """, unsafe_allow_html=True)

# Faz 6: Dinamik Oyunlaştırma (Etki) Algoritması
best_start = schedule['best_start_idx']

base_score = 40 # Sisteme giriş ve bilinç puanı

if best_start == current_hour:
    action_bonus = 40 # Zaten en mükemmel zamanda (Zirve Puanı)
else:
    action_bonus = 20 # Gelecekteki bir saate erteleme fedakarlığı puanı

tl_bonus = min(20, sav_tl * 10) # TL başına 10 puan, maksimum 20
kg_bonus = min(20, sav_kg * 500) # kg başına 500 puan, maksimum 20

score = int(base_score + action_bonus + tl_bonus + kg_bonus)
score = min(100, max(0, score)) # 0-100 sınırları içinde tut
    
auto_optimized = st.session_state.get("auto_optimized", False)

if st.button("Yeşil Zamanlamayı Onayla", type="primary", use_container_width=True) or auto_optimized:
    st.toast("⚡ Yeşil Priz: Zamanlama başarıyla kuruldu!", icon="✅")
    st.success(f"Cihazınız {schedule['best_time_str']} saatinde otomatik olarak şarj olmaya başlayacak.")
    
    # Yeşil Puan sadece onaydan sonra gösterilir
    render_sustainability_score(score)
    
    # Faz 2: IoT Vizyon Uyarısı (Jüri Savunması)
    st.info(f"🔌 Lütfen cihazınızın (Örn: Çamaşır Makinesi) zamanlayıcısını saat {schedule['best_time_str']}'e kurun. (Faz 2: Apple HomeKit ve Akıllı Priz entegrasyonu ile bu işlem otomatik yapılacaktır.)")
    
    # Oyunlaştırma istatistiklerine kaydet
    if "total_score" not in st.session_state:
        st.session_state.total_score = 0
    if "saved_carbon" not in st.session_state:
        st.session_state.saved_carbon = 0.0
        
    st.session_state.total_score += int(score)
    
    # Eğer puant (en kötü) saate kıyaslama UX'i çalıştıysa, o rakamı profile ekle
    if sav_tl == 0 and current_hour == schedule['best_start_idx']:
        st.session_state.saved_carbon += prevented_carbon_kg
    else:
        st.session_state.saved_carbon += sav_kg
    
    if auto_optimized:
        st.session_state.auto_optimized = False

st.markdown("<hr style='border-color: rgba(255,255,255,0.1); margin: 30px 0;'>", unsafe_allow_html=True)
render_trend_chart(df_market, schedule['best_start_idx'], charge_duration)
