import streamlit as st
from ui.components import apply_custom_css

st.set_page_config(page_title="Profilim", page_icon="🏆", layout="wide")
apply_custom_css()

st.markdown("<h2 style='text-align: center;'>🏆 Oyunlaştırma ve Etki</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #94a3b8;'>Yeşil Priz ile yaptığınız çevreci seçimlerin dünya üzerindeki etkisi.</p>", unsafe_allow_html=True)

# Session state'den verileri al veya 0 olarak başlat
total_score = st.session_state.get("total_score", 0)
saved_carbon = st.session_state.get("saved_carbon", 0.0)

st.markdown("<br>", unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown(f"""
    <div style="background: rgba(16, 185, 129, 0.1); 
                border: 1px solid #10b981; 
                border-radius: 12px; 
                padding: 25px; 
                text-align: center;
                height: 200px;">
        <h3 style="margin:0; color:#10b981; font-size: 1.5rem;">🌟 Toplam Yeşil Puan</h3>
        <h1 style="margin:15px 0; color:#f8fafc; font-size: 3rem;">{total_score}</h1>
        <p style="margin:0; color:#cbd5e1; font-size: 0.95rem;">Zamanlama onayladıkça artar.</p>
    </div>
    """, unsafe_allow_html=True)
    
with col2:
    str_kg = f"{saved_carbon*1000:.1f} g" if saved_carbon < 1.0 else f"{saved_carbon:.2f} kg"
    if saved_carbon == 0: str_kg = "0.00 kg"
    
    st.markdown(f"""
    <div style="background: rgba(56, 189, 248, 0.1); 
                border: 1px solid #38bdf8; 
                border-radius: 12px; 
                padding: 25px; 
                text-align: center;
                height: 200px;">
        <h3 style="margin:0; color:#38bdf8; font-size: 1.5rem;">🌳 Kurtarılan Karbon</h3>
        <h1 style="margin:15px 0; color:#f8fafc; font-size: 3rem;">{str_kg}</h1>
        <p style="margin:0; color:#cbd5e1; font-size: 0.95rem;">Önlenebilen CO₂ emisyonu.</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br><hr style='border-color: rgba(255,255,255,0.1);'><br>", unsafe_allow_html=True)

st.subheader("Rozetleriniz")
if total_score >= 500:
    st.success("🥇 **Dünya Koruyucusu** - 500 Yeşil Puanı aştınız!")
elif total_score >= 100:
    st.info("🥈 **Çevre Dostu** - 100 Yeşil Puanı aştınız!")
elif total_score > 0:
    st.warning("🥉 **Yeşil Acemi** - İlk çevreci şarjınızı planladınız!")
else:
    st.markdown("<p style='color: #64748b; font-style: italic;'>Henüz bir rozet kazanmadınız. Akıllı Planlama sekmesinden ilk şarjınızı zamanlayın!</p>", unsafe_allow_html=True)

st.markdown("<br><hr style='border-color: rgba(255,255,255,0.1);'><br>", unsafe_allow_html=True)

# Faz 5: Ödül Havuzu ve İş Modeli (Pitch Polish)
st.subheader("🎁 Partner Ödülleri (Çok Yakında!)")
st.markdown("<p style='color: #cbd5e1; font-size: 0.95rem;'>Kazandığınız Yeşil Puanları gerçek hayattaki ödüllere dönüştürün. (Bu bölüm B2B Gelir Modeli vizyonumuzdur.)</p>", unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)

def render_reward(icon, title, req_score, current_score):
    if current_score >= req_score:
        bg = "rgba(16, 185, 129, 0.15)"
        border = "1px solid #10b981"
        opacity = "1.0"
        status_text = "🔓 Kilit Açıldı"
        status_color = "#10b981"
    else:
        bg = "rgba(255, 255, 255, 0.03)"
        border = "1px dashed rgba(255,255,255,0.2)"
        opacity = "0.5"
        status_text = f"🔒 {req_score} Puan"
        status_color = "#64748b"

    return f"""
    <div style="background: {bg}; border: {border}; border-radius: 12px; padding: 20px; text-align: center; opacity: {opacity}; transition: all 0.3s ease;">
        <h1 style="margin: 0; font-size: 2.5rem;">{icon}</h1>
        <h4 style="margin: 10px 0; color: #f8fafc;">{title}</h4>
        <p style="color: {status_color}; font-weight: bold; margin:0;">{status_text}</p>
    </div>
    """

with c1:
    st.markdown(render_reward("☕", "Ücretsiz Kahve", 1000, total_score), unsafe_allow_html=True)
    
with c2:
    st.markdown(render_reward("🛵", "50₺ İndirim", 2500, total_score), unsafe_allow_html=True)

with c3:
    st.markdown(render_reward("⚡", "%5 Fatura İndirimi", 5000, total_score), unsafe_allow_html=True)
