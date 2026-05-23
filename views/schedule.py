import streamlit as st
import plotly.graph_objects as go
from datetime import datetime
from ui.components import clean_html, format_cost, format_carbon, render_device_selector
from core.algorithm import calculate_best_schedule

def render_bar_chart(df_market, best_start_idx, charge_duration):
    fig = go.Figure()
    
    # Arka plan bar'lari (Gri/Kirmizi tonlari)
    fig.add_trace(go.Bar(
        x=df_market['Saat'],
        y=df_market['Fosil_Oran'],
        marker_color='rgba(255, 255, 255, 0.2)',
        name="Karbon Yoğunluğu"
    ))
    
    # Yeşil Pencere Vurgusu (Green Window)
    start_hour = df_market['Saat'].iloc[best_start_idx]
    end_idx = min(best_start_idx + charge_duration, len(df_market) - 1)
    end_hour = df_market['Saat'].iloc[end_idx]
    if start_hour == end_hour and end_idx < len(df_market) - 1:
        end_hour = df_market['Saat'].iloc[end_idx + 1]

    fig.add_vrect(
        x0=start_hour, x1=end_hour,
        fillcolor="rgba(46, 204, 113, 0.2)", opacity=1,
        layer="above", line_width=2, line_color="#2ECC71",
        annotation_text=f"🟢 Yeşil Pencere<br>{start_hour} - {end_hour}", 
        annotation_position="top left",
        annotation_font_size=12, annotation_font_color="#2ECC71"
    )

    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        margin=dict(l=0, r=0, t=10, b=0),
        height=200,
        dragmode=False,
        xaxis=dict(showgrid=False, color="#94a3b8", fixedrange=True, tickfont=dict(size=10)),
        yaxis=dict(showgrid=False, showticklabels=False, fixedrange=True)
    )
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

def show_schedule(df_market):
    st.markdown("<h2>Akıllı Planlama</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #94a3b8; font-size: 0.9rem; margin-bottom: 20px;'>Enerji tüketiminizi en yeşil ve uygun maliyetli saatlere optimize edin.</p>", unsafe_allow_html=True)
    
    # Cihaz Secimi (Pills) synced with st.session_state
    render_device_selector()
    device = st.session_state.device
    
    if device == "EV Şarj":
        capacity_kwh = 60
        charge_duration = 4
        points = 100
    elif device == "Telefon":
        capacity_kwh = 0.015
        charge_duration = 1
        points = 15
    else:  # Bilgisayar
        capacity_kwh = 0.1
        charge_duration = 2
        points = 30
        
    current_hour = datetime.now().hour
    schedule = calculate_best_schedule(df_market, current_hour, charge_duration, capacity_kwh)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Karbon Yoğunluğu & Saatler Card (using st.container)
    with st.container(border=True):
        st.markdown(clean_html("""
            <p style='color: #94a3b8; font-size: 0.75rem; font-weight: 600; letter-spacing: 1px; margin-bottom: 10px;'>KARBON YOĞUNLUĞU & SAATLER</p>
        """), unsafe_allow_html=True)
        render_bar_chart(df_market, schedule['best_start_idx'], charge_duration)
    
    # Karsilastirmali Etki Analizi Card (using st.container)
    with st.container(border=True):
        st.markdown(clean_html("""
            <p style='color: #94a3b8; font-size: 0.75rem; font-weight: 600; letter-spacing: 1px; margin-bottom: 15px;'>KARŞILAŞTIRMALI ETKİ ANALİZİ</p>
        """), unsafe_allow_html=True)
        
        current_cost = schedule.get("current_cost_tl", 45.0)
        current_carbon = schedule.get("current_carbon_kg", 5.2)
        best_cost = schedule.get("best_cost_tl", 18.0)
        best_carbon = schedule.get("best_carbon_kg", 0.8)
        
        # Determine values to show
        if schedule["is_best_now"]:
            worst_cost = schedule.get("worst_cost_tl", 45.0)
            worst_carbon = schedule.get("worst_carbon_kg", 5.2)
            
            savings_cost_val = worst_cost - best_cost
            savings_carbon_val = worst_carbon - best_carbon
            
            savings_cost_str = format_cost(savings_cost_val)
            savings_carbon_str = format_carbon(savings_carbon_val)
            
            worst_cost_str = format_cost(worst_cost)
            worst_carbon_str = format_carbon(worst_carbon)
            best_cost_str = format_cost(best_cost)
            best_carbon_str = format_carbon(best_carbon)
            
            comparison_html = f"""
            <div style='background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; padding: 12px; display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;'>
                <div style='display:flex; align-items:center; gap: 10px;'>
                    <span>🕒</span> <span style='color: #94a3b8; font-weight: 500;'>Peak (Puant) Saatte Şarj Edilse</span>
                </div>
                <div style='text-align: right;'>
                    <div style='font-size: 1.1rem; font-weight: 700; color: #F8F9F9;'>{worst_cost_str}</div>
                    <div style='font-size: 0.75rem; color: #e74c3c;'>{worst_carbon_str} CO2</div>
                </div>
            </div>
            """
            savings_desc = f"Şu an en iyi saatte şarj ediyorsunuz! Ertelemeye gerek kalmadan peak saatlere kıyasla <b style='color:#2ECC71;'>{savings_cost_str} tasarruf</b> ediyor ve <b style='color:#2ECC71;'>{savings_carbon_str} karbon salınımını</b> önlüyorsunuz."
        else:
            savings_cost_val = current_cost - best_cost
            savings_carbon_val = current_carbon - best_carbon
            
            savings_cost_str = format_cost(savings_cost_val)
            savings_carbon_str = format_carbon(savings_carbon_val)
            
            current_cost_str = format_cost(current_cost)
            current_carbon_str = format_carbon(current_carbon)
            best_cost_str = format_cost(best_cost)
            best_carbon_str = format_carbon(best_carbon)
            
            comparison_html = f"""
            <div style='background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; padding: 12px; display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;'>
                <div style='display:flex; align-items:center; gap: 10px;'>
                    <span>🕒</span> <span style='color: #94a3b8; font-weight: 500;'>Şimdi Şarj Edersen</span>
                </div>
                <div style='text-align: right;'>
                    <div style='font-size: 1.1rem; font-weight: 700; color: #F8F9F9;'>{current_cost_str}</div>
                    <div style='font-size: 0.75rem; color: #e74c3c;'>{current_carbon_str} CO2</div>
                </div>
            </div>
            """
            savings_desc = f"Erteleyerek <b style='color:#2ECC71;'>{savings_cost_str} tasarruf</b> edebilir ve <b style='color:#2ECC71;'>{savings_carbon_str} karbon salınımını</b> önleyebilirsiniz."

        st.markdown(clean_html(f"""
            {comparison_html}
            
            <div style='background: rgba(46,204,113,0.05); border: 1px solid rgba(46,204,113,0.3); border-radius: 12px; padding: 12px; display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;'>
                <div style='display:flex; align-items:center; gap: 10px;'>
                    <span>🌱</span> 
                    <div>
                        <div style='color: #2ECC71; font-weight: 600;'>Yeşil Zamanlama</div>
                        <div style='font-size: 0.75rem; color: #2ECC71; opacity: 0.8;'>Hedef: {schedule['best_time_str']}</div>
                    </div>
                </div>
                <div style='text-align: right;'>
                    <div style='font-size: 1.1rem; font-weight: 700; color: #2ECC71;'>{best_cost_str}</div>
                    <div style='font-size: 0.75rem; color: #2ECC71;'>{best_carbon_str} CO2</div>
                </div>
            </div>
            
            <div style='display:flex; gap: 10px; align-items:flex-start;'>
                <span>💡</span>
                <span style='font-size: 0.85rem; color: #94a3b8; line-height: 1.4;'>{savings_desc}</span>
            </div>
        """), unsafe_allow_html=True)
        
    scheduled_today = st.session_state.get("scheduled_today", [])
    limit = 2 if device == "Telefon" else 1
    device_count = scheduled_today.count(device)
    is_already_scheduled = device_count >= limit
    
    if is_already_scheduled:
        btn_text = "🔒 Bugün İçin Zamanlandı"
        st.button(btn_text, disabled=True)
        st.markdown(clean_html(f"""
            <div style='background-color: rgba(243, 156, 18, 0.1); 
                        border: 1.5px solid #F39C12; 
                        border-radius: 12px; 
                        padding: 10px 14px; 
                        margin-top: 10px; 
                        font-size: 0.85rem; 
                        color: #F39C12; 
                        text-align: center; 
                        line-height: 1.4;
                        font-weight: 500;'>
                ⚠️ Bu cihaz bugün için limitine ({limit} kez) ulaştı. Yeni puanlar için yarını bekleyebilir veya başka bir cihaz seçebilirsiniz.
            </div>
        """), unsafe_allow_html=True)
    else:
        btn_text = "✅ Hemen Şarj Etmeyi Onayla" if schedule["is_best_now"] else "✅ Plana Uygun Zamanla"
        if st.button(btn_text):
            # Accumulate metrics in session state
            st.session_state.total_score += points
            st.session_state.total_carbon_saved += schedule["carbon_savings_kg"]
            st.session_state.total_money_saved += schedule["savings_tl"]
            
            # Mark device as scheduled
            st.session_state.scheduled_today.append(device)
            
            # Log session into session history
            device_emoji = "🚗" if device == "EV Şarj" else ("📱" if device == "Telefon" else "💻")
            st.session_state.approved_sessions.insert(0, {
                "device": "EV Şarj" if device == "EV Şarj" else ("Telefon" if device == "Telefon" else "Laptop"),
                "emoji": device_emoji,
                "time": datetime.now().strftime("Bugün, %H:%M"),
                "points": points,
                "carbon_saved": schedule["carbon_savings_kg"]
            })
            
            st.session_state.show_toast = f"Tebrikler! {points} Puan kazandınız."
            st.rerun()
            
        remaining_rights = limit - device_count
        if device == "Telefon":
            rights_text = f"Bu cihaz için bugün {remaining_rights} şarj hakkınız kaldı. Bu eylemle +{points} Yeşil Puan kazanacaksınız."
        else:
            rights_text = f"Bu cihaz için bugün {remaining_rights} şarj hakkınız var. Bu eylemle +{points} Yeşil Puan kazanacaksınız."
            
        st.markdown(f"<p style='text-align: center; color: #94a3b8; font-size: 0.8rem; margin-top: 10px;'>{rights_text}</p>", unsafe_allow_html=True)
