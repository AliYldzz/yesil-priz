import streamlit as st
from ui.components import clean_html

def show_rewards():
    st.markdown("<h2>Ödül Mağazası</h2>", unsafe_allow_html=True)
    
    score = st.session_state.get("total_score", 0)
    
    # Profil ve Ilerleme Karti
    progress_pct = min(100, (score / 2000) * 100)
    st.markdown(clean_html(f"""
        <div class='premium-card' style='padding: 24px;'>
            <div style='display: flex; align-items: center; gap: 15px; margin-bottom: 20px;'>
                <div style='width: 50px; height: 50px; border-radius: 50%; background: #2ECC71; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; border: 2px solid #2ECC71;'>👩🏽‍💼</div>
                <div>
                    <h3 style='margin: 0; font-size: 1.2rem;'>Ayşe Yılmaz</h3>
                    <p style='margin: 0; color: #94a3b8; font-size: 0.8rem;'>Süper Yeşil Kahraman Adayı</p>
                </div>
            </div>
            
            <div style='display: flex; justify-content: space-between; margin-bottom: 8px;'>
                <span style='color: #94a3b8; font-size: 0.8rem; font-weight: 600;'>Seviye İlerlemesi</span>
                <span style='color: #2ECC71; font-weight: 700;'>{score} / 2000</span>
            </div>
            
            <div style='background: rgba(0,0,0,0.3); border-radius: 10px; height: 8px; width: 100%; margin-bottom: 12px; overflow: hidden;'>
                <div style='background: #2ECC71; width: {progress_pct}%; height: 100%; border-radius: 10px;'></div>
            </div>
            
            <p style='margin: 0; color: #94a3b8; font-size: 0.75rem;'>Süper Yeşil Kahraman olmak için {max(0, 2000 - score)} puan daha!</p>
        </div>
    """), unsafe_allow_html=True)
    
    # Kategori Haplari (Pills)
    st.markdown(clean_html("""
        <div style='display: flex; gap: 10px; margin-bottom: 25px; overflow-x: auto; padding-bottom: 5px;'>
            <div style='background: rgba(46, 204, 113, 0.1); border: 1px solid #2ECC71; color: #2ECC71; padding: 6px 16px; border-radius: 20px; font-size: 0.8rem; font-weight: 600; white-space: nowrap;'>🍴 Yiyecek & İçecek</div>
            <div style='background: #1E2B38; border: 1px solid rgba(255,255,255,0.1); color: #94a3b8; padding: 6px 16px; border-radius: 20px; font-size: 0.8rem; font-weight: 500; white-space: nowrap;'>🛍️ Alışveriş</div>
            <div style='background: #1E2B38; border: 1px solid rgba(255,255,255,0.1); color: #94a3b8; padding: 6px 16px; border-radius: 20px; font-size: 0.8rem; font-weight: 500; white-space: nowrap;'>⚡ Fatura</div>
        </div>
    """), unsafe_allow_html=True)
    
    # Odul Kartlari
    
    # Getir (Threshold: 800 pts)
    getir_unlocked = score >= 800
    getir_btn_html = "<div style='background: #2ECC71; color: #1E2B38; padding: 8px 24px; border-radius: 8px; font-weight: 700; font-size: 0.9rem; cursor: pointer;'>Kullan</div>" if getir_unlocked else "<div style='background: rgba(0,0,0,0.2); border: 1px solid rgba(255,255,255,0.1); color: #94a3b8; padding: 8px 24px; border-radius: 8px; font-weight: 600; font-size: 0.9rem;'>🔒 Kilitli</div>"
    getir_badge_html = "<span style='background: rgba(46, 204, 113, 0.2); color: #2ECC71; padding: 2px 8px; border-radius: 10px; font-size: 0.7rem;'>Mevcut</span>" if getir_unlocked else f"<span style='background: rgba(255,255,255,0.05); color: #94a3b8; padding: 2px 8px; border-radius: 10px; font-size: 0.7rem;'>{800 - score} puan eksik</span>"
    getir_opacity = "1.0" if getir_unlocked else "0.7"
    
    st.markdown(clean_html(f"""
        <div class='premium-card' style='padding: 20px; opacity: {getir_opacity};'>
            <div style='display: flex; justify-content: space-between; margin-bottom: 15px;'>
                <div>
                    {getir_badge_html}
                    <h2 style='margin: 5px 0 0 0;'>Getir</h2>
                    <p style='margin: 0; color: #94a3b8; font-size: 0.9rem;'>₺50 İndirim Çeki</p>
                </div>
                <div style='font-size: 2.5rem; opacity: 0.2;'>🛒</div>
            </div>
            
            <div style='display: flex; justify-content: space-between; align-items: center;'>
                <h3 style='margin: 0; color: #2ECC71;'>800 pts</h3>
                {getir_btn_html}
            </div>
        </div>
    """), unsafe_allow_html=True)
    
    # Kahve (Threshold: 1750 pts)
    starbucks_unlocked = score >= 1750
    starbucks_btn_html = "<div style='background: #2ECC71; color: #1E2B38; padding: 8px 24px; border-radius: 8px; font-weight: 700; font-size: 0.9rem; cursor: pointer;'>Kullan</div>" if starbucks_unlocked else "<div style='background: rgba(0,0,0,0.2); border: 1px solid rgba(255,255,255,0.1); color: #94a3b8; padding: 8px 24px; border-radius: 8px; font-weight: 600; font-size: 0.9rem;'>🔒 Kilitli</div>"
    starbucks_badge_html = "<span style='background: rgba(46, 204, 113, 0.2); color: #2ECC71; padding: 2px 8px; border-radius: 10px; font-size: 0.7rem;'>Mevcut</span>" if starbucks_unlocked else f"<span style='background: rgba(255,255,255,0.05); color: #94a3b8; padding: 2px 8px; border-radius: 10px; font-size: 0.7rem;'>{1750 - score} puan eksik</span>"
    starbucks_opacity = "1.0" if starbucks_unlocked else "0.7"
    
    st.markdown(clean_html(f"""
        <div class='premium-card' style='padding: 20px; opacity: {starbucks_opacity};'>
            <div style='display: flex; justify-content: space-between; margin-bottom: 15px;'>
                <div>
                    {starbucks_badge_html}
                    <h2 style='margin: 5px 0 0 0;'>Kahve</h2>
                    <p style='margin: 0; color: #94a3b8; font-size: 0.9rem;'>Ücretsiz Kahve</p>
                </div>
                <div style='font-size: 2.5rem; opacity: 0.2;'>☕</div>
            </div>
            
            <div style='display: flex; justify-content: space-between; align-items: center;'>
                <h3 style='margin: 0; color: #2ECC71;'>1750 pts</h3>
                {starbucks_btn_html}
            </div>
        </div>
    """), unsafe_allow_html=True)
    
    # Elektrik Faturasi (Goal: 5000 pts)
    fatura_pct = min(100, (score / 5000) * 100)
    st.markdown(clean_html(f"""
        <div class='premium-card' style='padding: 20px; border-color: rgba(46, 204, 113, 0.4);'>
            <div style='display: flex; justify-content: space-between; margin-bottom: 15px;'>
                <div>
                    <span style='background: rgba(46, 204, 113, 0.2); color: #2ECC71; padding: 2px 8px; border-radius: 10px; font-size: 0.7rem;'>Kilometre Taşı</span>
                    <h2 style='margin: 5px 0 0 0;'>Elektrik Faturası</h2>
                    <p style='margin: 0; color: #94a3b8; font-size: 0.9rem;'>Gelecek ayki faturada %10 İndirim</p>
                </div>
                <div style='font-size: 2.5rem; opacity: 0.2;'>⚡</div>
            </div>
            
            <div style='background: rgba(0,0,0,0.3); border-radius: 10px; height: 6px; width: 100%; margin-bottom: 8px;'>
                <div style='background: #2ECC71; width: {fatura_pct}%; height: 100%; border-radius: 10px;'></div>
            </div>
            
            <div style='display: flex; justify-content: space-between; align-items: center;'>
                <span style='color: #94a3b8; font-size: 0.75rem;'>{score} / 5000</span>
                <h3 style='margin: 0; color: #2ECC71;'>5000 pts</h3>
            </div>
        </div>
    """), unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    if st.button("🔄 Simülasyonu Sıfırla", use_container_width=True):
        st.session_state.total_score = 0
        st.session_state.total_carbon_saved = 0.0
        st.session_state.total_money_saved = 0.0
        st.session_state.approved_sessions = []
        st.session_state.scheduled_today = []
        st.session_state.notifications_read = False
        st.query_params.update({
            "p": "Rewards",
            "s": "0",
            "c": "0.0",
            "m": "0.0",
            "dev": st.session_state.get("device", "EV Şarj"),
            "h": "[]",
            "sc": "[]",
            "nr": "0"
        })
        st.rerun()
