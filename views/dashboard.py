import streamlit as st
from datetime import datetime
from ui.components import render_donut_chart, clean_html, format_cost, format_carbon, render_device_selector
from core.algorithm import calculate_best_schedule

def show_dashboard(df_market, live_status, data_source):
    # Device Selection synced with st.session_state
    render_device_selector()
    device = st.session_state.device

    # Set parameters depending on selected device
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

    ren_pct = live_status["ren_pct"]
    fos_pct = live_status["fos_pct"]

    # Current Renewable Energy Card (using Streamlit's native container styled like premium-card)
    with st.container(border=True):
        st.markdown(clean_html("""
            <p style='text-align: center; color: #94a3b8; font-size: 0.8rem; font-weight: 500; letter-spacing: 1px; margin-bottom: 10px;'>CURRENT RENEWABLE ENERGY</p>
        """), unsafe_allow_html=True)
        
        render_donut_chart(ren_pct, fos_pct)
        
        if ren_pct >= 50:
            msg = "⚡ Enerji şu an çok temiz!"
            color = "#2ECC71"
            bg = "rgba(46, 204, 113, 0.1)"
        else:
            msg = "⚠️ Şebeke fosil ağırlıklı!"
            color = "#e74c3c"
            bg = "rgba(231, 76, 60, 0.1)"
            
        st.markdown(clean_html(f"""
            <div style='background: {bg}; border: 1px solid {color}; color: {color}; 
                        padding: 8px 16px; border-radius: 20px; width: fit-content; 
                        margin: 0 auto 10px auto; text-align: center; font-weight: 600; font-size: 0.9rem;'>
                {msg}
            </div>
        """), unsafe_allow_html=True)

    # Dynamic Smart Suggestion Alert Card
    if schedule["is_best_now"]:
        alert_msg = "Şarj için en iyi zaman şu an. Güvenle başlayabilirsiniz."
    else:
        alert_msg = f"Şarj için en iyi zaman: {schedule['best_time_str']}. Cihazınızı bu saate planlayın."

    st.markdown(clean_html(f"""
        <div class="alert-card">
            <div style="font-size: 1.5rem;">💡</div>
            <div>
                <p style="margin: 0; color: #94a3b8; font-size: 0.8rem;">Akıllı Öneri</p>
                <p style="margin: 0; font-weight: 600; font-size: 1rem;">{alert_msg}</p>
            </div>
        </div>
    """), unsafe_allow_html=True)

    # Dynamic Impact Savings Cards (depending on schedule calculation)
    col1, col2 = st.columns(2)
    
    label_co2 = "CO2 Önlenen<br>Karbon"
    label_cost = "💰 Önlenen Ekstra<br>Maliyet"
    
    formatted_carbon_saved = format_carbon(schedule['carbon_savings_kg'])
    formatted_money_saved = format_cost(schedule['savings_tl'])
    
    with col1:
        st.markdown(clean_html(f"""
            <div style='background: #1E2B38; border: 1px solid rgba(255,255,255,0.05); border-radius: 16px; padding: 16px; min-height: 105px;'>
                <p style='color: #94a3b8; font-size: 0.75rem; margin-bottom: 8px;'>{label_co2}</p>
                <h3 style='margin: 0;'>{formatted_carbon_saved}</h3>
            </div>
        """), unsafe_allow_html=True)
    with col2:
        st.markdown(clean_html(f"""
            <div style='background: #1E2B38; border: 1px solid rgba(255,255,255,0.05); border-radius: 16px; padding: 16px; min-height: 105px;'>
                <p style='color: #94a3b8; font-size: 0.75rem; margin-bottom: 8px;'>{label_cost}</p>
                <h3 style='margin: 0;'>{formatted_money_saved}</h3>
            </div>
        """), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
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
        btn_text = "✅ Hemen Şarj Etmeyi Onayla" if schedule["is_best_now"] else "✅ Yeşil Zamanlamayı Onayla"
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
