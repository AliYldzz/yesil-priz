import streamlit as st
import plotly.express as px
from ui.components import clean_html, format_carbon

def show_impact():
    st.markdown("<h2>Sürdürülebilirlik Etkiniz</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #94a3b8; font-size: 0.9rem; margin-bottom: 20px;'>Dünya çapında %5'lik dilimdesiniz!</p>", unsafe_allow_html=True)
    
    score = st.session_state.get("total_score", 0)
    carbon_saved = st.session_state.get("total_carbon_saved", 0.0)
    sessions = st.session_state.get("approved_sessions", [])
    
    # Toplam Puan Karti
    st.markdown(clean_html(f"""
        <div class='premium-card' style='text-align: center;'>
            <div style='background: rgba(46, 204, 113, 0.1); width: 60px; height: 60px; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin: 0 auto 10px auto;'>
                <span style='font-size: 1.5rem;'>🍃</span>
            </div>
            <p style='color: #94a3b8; font-size: 0.75rem; font-weight: 600; letter-spacing: 1px; margin-bottom: 5px;'>TOPLAM PUAN</p>
            <h1 style='margin: 0; color: #2ECC71; font-size: 3rem;'>{score}</h1>
        </div>
    """), unsafe_allow_html=True)
    
    # Karbon Hedefi Donut (Goal: 50.0 kg CO2)
    with st.container(border=True):
        st.markdown(clean_html("""
            <p style='text-align: center; color: #94a3b8; font-size: 0.75rem; font-weight: 600; letter-spacing: 1px; margin-bottom: 10px;'>BU AYKİ KARBON HEDEFİ (50 kg)</p>
        """), unsafe_allow_html=True)
        
        goal = 50.0
        completed = min(goal, carbon_saved)
        remaining = max(0.0, goal - carbon_saved)
        
        # If no carbon is saved, to display the pie chart properly we use 0.0001 and 50
        pie_completed = completed if carbon_saved > 0 else 0.0001
        pie_remaining = remaining if carbon_saved > 0 else goal
        
        fig = px.pie(
            names=["Tamamlanan", "Kalan"],
            values=[pie_completed, pie_remaining],
            hole=0.85,
            color_discrete_sequence=["#2ECC71", "#1E2B38"]
        )
        fig.update_traces(
            textinfo='none',
            hoverinfo='none',
            marker=dict(line=dict(color='#1E2B38', width=0)),
            sort=False
        )
        
        progress_pct = min(100.0, (carbon_saved / goal) * 100)
        
        fig.update_layout(
            showlegend=False,
            margin=dict(t=0, b=0, l=0, r=0), 
            height=150,
            paper_bgcolor='rgba(0,0,0,0)', 
            plot_bgcolor='rgba(0,0,0,0)',
            annotations=[
                dict(text=f"<b>%{progress_pct:.0f}</b>", x=0.5, y=0.55, font_size=28, font_color="white", showarrow=False),
                dict(text="Tamamlandı", x=0.5, y=0.35, font_size=10, font_color="#94a3b8", showarrow=False)
            ]
        )
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
    
    # Rozetler
    badge_1_unlocked = len(sessions) >= 10
    badge_1_status = "ROZET KAZANILDI" if badge_1_unlocked else f"{len(sessions)}/10 Şarj"
    badge_1_bg = "rgba(46, 204, 113, 0.2)" if badge_1_unlocked else "rgba(255, 255, 255, 0.05)"
    badge_1_color = "#2ECC71" if badge_1_unlocked else "#94a3b8"
    
    badge_2_unlocked = carbon_saved >= 50.0
    badge_2_status = "ROZET KAZANILDI" if badge_2_unlocked else f"{carbon_saved:.1f}/50 kg CO2"
    badge_2_bg = "rgba(46, 204, 113, 0.2)" if badge_2_unlocked else "rgba(255, 255, 255, 0.05)"
    badge_2_color = "#2ECC71" if badge_2_unlocked else "#94a3b8"

    st.markdown(clean_html(f"""
        <div style='background: #1E2B38; border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; padding: 16px; display: flex; align-items: center; gap: 15px; margin-bottom: 15px;'>
            <div style='background: rgba(255,255,255,0.1); padding: 12px; border-radius: 8px; font-size: 1.5rem;'>🏅</div>
            <div>
                <h4 style='margin: 0; color: #F8F9F9; font-size: 1rem;'>10 Şarjda Yeşil Kalındı</h4>
                <div style='background: {badge_1_bg}; color: {badge_1_color}; font-size: 0.65rem; padding: 2px 8px; border-radius: 10px; display: inline-block; margin-top: 4px; font-weight: 600;'>{badge_1_status}</div>
            </div>
        </div>
        
        <div style='background: #1E2B38; border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; padding: 16px; display: flex; align-items: center; gap: 15px; margin-bottom: 25px;'>
            <div style='background: rgba(255,255,255,0.1); padding: 12px; border-radius: 8px; font-size: 1.5rem;'>🌲</div>
            <div>
                <h4 style='margin: 0; color: #F8F9F9; font-size: 1rem;'>50kg CO2 Önlediniz</h4>
                <div style='background: {badge_2_bg}; color: {badge_2_color}; font-size: 0.65rem; padding: 2px 8px; border-radius: 10px; display: inline-block; margin-top: 4px; font-weight: 600;'>{badge_2_status}</div>
            </div>
        </div>
    """), unsafe_allow_html=True)
    
    # Gecmis
    st.markdown("<p style='color: #94a3b8; font-size: 0.75rem; font-weight: 600; letter-spacing: 1px;'>SON ŞARJ OTURUMLARI</p>", unsafe_allow_html=True)
    
    if not sessions:
        st.markdown(clean_html("""
            <div class='premium-card' style='text-align: center; padding: 30px 20px;'>
                <span style='font-size: 2rem; display: block; margin-bottom: 10px;'>⚡</span>
                <p style='color: #cbd5e1; font-size: 0.9rem; margin-bottom: 0;'>Henüz yeşil şarj planı onaylamadınız.</p>
                <p style='color: #94a3b8; font-size: 0.8rem; margin-top: 4px;'>Zamanlama onaylayarak karbon tasarrufu yapabilir ve puan kazanabilirsiniz!</p>
            </div>
        """), unsafe_allow_html=True)
    else:
        # Loop over logged sessions
        session_rows_html = ""
        for idx, s in enumerate(sessions[:5]):  # Display last 5 sessions
            is_last = (idx == len(sessions[:5]) - 1)
            border_style = "none" if is_last else "1px solid rgba(255,255,255,0.05)"
            formatted_carbon_saved = format_carbon(s["carbon_saved"])
            
            session_rows_html += f"""
            <div style='padding: 12px 10px; border-bottom: {border_style}; display: flex; justify-content: space-between; align-items: center;'>
                <div style='display: flex; gap: 10px; align-items: center;'>
                    <div style='background: rgba(0,0,0,0.2); padding: 8px; border-radius: 8px; font-size: 1.1rem;'>{s['emoji']}</div>
                    <div>
                        <div style='font-weight: 600; font-size: 0.9rem; color: #F8F9F9;'>{s['device']}</div>
                        <div style='color: #94a3b8; font-size: 0.75rem;'>{s['time']}</div>
                    </div>
                </div>
                <div style='text-align: right;'>
                    <div style='color: #2ECC71; font-weight: 600; font-size: 0.9rem;'>+{s['points']} pts</div>
                    <div style='color: #94a3b8; font-size: 0.75rem;'>{formatted_carbon_saved} CO2</div>
                </div>
            </div>
            """
            
        st.markdown(clean_html(f"""
            <div class='premium-card' style='padding: 8px;'>
                {session_rows_html}
            </div>
        """), unsafe_allow_html=True)
