import streamlit as st
import json
import urllib.parse

# MUST be first Streamlit command
st.set_page_config(page_title="Yeşil Priz", page_icon="⚡", layout="centered", initial_sidebar_state="collapsed")

from data.epias_client import get_epias_data, get_historical_average
from core.notifications import generate_notifications
from ui.components import apply_custom_css, clean_html
from views.dashboard import show_dashboard
from views.schedule import show_schedule
from views.impact import show_impact
from views.rewards import show_rewards

# Apply CSS immediately
apply_custom_css()

# HACK: Read state from query params to persist them across browser reloads/navigations
query_params = st.query_params

# Validate page parameter
allowed_pages = ["Dashboard", "Schedule", "Impact", "Rewards"]
current_page = query_params.get("p", "Dashboard")
if current_page not in allowed_pages:
    current_page = "Dashboard"

# Restore state variables
# 1. Device validation
allowed_devices = ["EV Şarj", "Telefon", "Bilgisayar"]
if "device" not in st.session_state:
    dev_val = query_params.get("dev", "EV Şarj")
    if dev_val not in allowed_devices:
        dev_val = "EV Şarj"
    st.session_state.device = dev_val

# 2. Total score validation
if "total_score" not in st.session_state:
    try:
        score_val = int(query_params.get("s", "0"))
        if score_val < 0:
            score_val = 0
    except:
        score_val = 0
    st.session_state.total_score = score_val

# 3. Total carbon validation
if "total_carbon_saved" not in st.session_state:
    try:
        carbon_val = float(query_params.get("c", "0.0"))
        if carbon_val < 0.0:
            carbon_val = 0.0
    except:
        carbon_val = 0.0
    st.session_state.total_carbon_saved = carbon_val

# 4. Total money validation
if "total_money_saved" not in st.session_state:
    try:
        money_val = float(query_params.get("m", "0.0"))
        if money_val < 0.0:
            money_val = 0.0
    except:
        money_val = 0.0
    st.session_state.total_money_saved = money_val

# 5. Approved sessions validation (XSS Protection)
if "approved_sessions" not in st.session_state:
    sessions_json = query_params.get("h", "[]")
    validated_sessions = []
    try:
        sessions_val = json.loads(sessions_json)
        if isinstance(sessions_val, list):
            for s in sessions_val:
                if isinstance(s, dict):
                    # Check all required keys exist and match types/allowed values
                    s_device = s.get("device", "")
                    s_emoji = s.get("emoji", "")
                    s_time = s.get("time", "")
                    s_points = s.get("points", 0)
                    s_carbon = s.get("carbon_saved", 0.0)
                    
                    if (s_device in ["EV Şarj", "Telefon", "Laptop", "Bilgisayar", "Araba"] and 
                        s_emoji in ["🚗", "📱", "💻"] and 
                        isinstance(s_time, str) and len(s_time) < 50 and
                        isinstance(s_points, (int, float)) and
                        isinstance(s_carbon, (int, float))):
                        
                        # Sanitize time string to prevent raw HTML / Javascript injection
                        sanitized_time = s_time.replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("'", "&#x27;")
                        validated_sessions.append({
                            "device": s_device,
                            "emoji": s_emoji,
                            "time": sanitized_time,
                            "points": int(s_points),
                            "carbon_saved": float(s_carbon)
                        })
    except:
        pass
    st.session_state.approved_sessions = validated_sessions

# 6. Scheduled today validation
if "scheduled_today" not in st.session_state:
    scheduled_json = query_params.get("sc", "[]")
    validated_scheduled = []
    try:
        scheduled_val = json.loads(scheduled_json)
        if isinstance(scheduled_val, list):
            for dev in scheduled_val:
                if dev in allowed_devices:
                    validated_scheduled.append(dev)
    except:
        pass
    st.session_state.scheduled_today = validated_scheduled

# 7. Notifications read validation
if "notifications_read" not in st.session_state:
    st.session_state.notifications_read = (query_params.get("nr", "0") == "1")

# Helper function to generate navigation links containing state in URL
def get_nav_url(page_name):
    score = st.session_state.get("total_score", 0)
    carbon = st.session_state.get("total_carbon_saved", 0.0)
    money = st.session_state.get("total_money_saved", 0.0)
    sessions = st.session_state.get("approved_sessions", [])
    device = st.session_state.get("device", "EV Şarj")
    scheduled = st.session_state.get("scheduled_today", [])
    notifs_read = st.session_state.get("notifications_read", False)
    
    # Serialize sessions and scheduled today to a compact JSON string
    try:
        sessions_json = json.dumps(sessions)
    except:
        sessions_json = "[]"
        
    try:
        scheduled_json = json.dumps(scheduled)
    except:
        scheduled_json = "[]"
        
    params = {
        "p": page_name,
        "s": score,
        "c": round(carbon, 4),
        "m": round(money, 4),
        "dev": device,
        "h": sessions_json,
        "sc": scheduled_json,
        "nr": "1" if notifs_read else "0"
    }
    
    query_string = urllib.parse.urlencode(params)
    return f"?{query_string}"

df_market, live_status, data_source = get_epias_data()

# Show pending banner if set in session state (to survive st.rerun)
show_banner = False
banner_message = ""
if "show_toast" in st.session_state and st.session_state.show_toast:
    show_banner = True
    banner_message = st.session_state.show_toast
    st.session_state.show_toast = None

# --- Top Header ---
col_header_left, col_header_right = st.columns([5, 1])
with col_header_left:
    if data_source == "api":
        indicator_html = "<span style='color: #2ECC71; font-size: 0.8rem; font-weight: 600; display: inline-flex; align-items: center; gap: 6px;'><span style='font-size: 0.9rem;'>●</span> Canlı Veri (EPİAŞ)</span>"
    else:
        indicator_html = "<span style='color: #F39C12; font-size: 0.8rem; font-weight: 600; display: inline-flex; align-items: center; gap: 6px;'><span style='font-size: 0.9rem;'>●</span> Çevrimdışı (Simüle Veri)</span>"
    
    st.markdown(clean_html(f"""
        <div style='display: flex; flex-direction: column; margin-bottom: 10px;'>
            <h2 style='margin: 0; padding: 0; line-height: 1.1;'>Yeşil Priz</h2>
            <div style='margin-top: 2px;'>{indicator_html}</div>
        </div>
    """), unsafe_allow_html=True)
    
with col_header_right:
    # Notification Bell with unread indicator
    bell_label = "🔔"
    if not st.session_state.get("notifications_read", False):
        bell_label = "🔔 🔴"
        
    if st.button(bell_label, key="bell_btn_global", use_container_width=True):
        st.session_state.show_notifications = not st.session_state.get("show_notifications", False)
        st.session_state.notifications_read = True
        st.query_params.update({"nr": "1"})
        st.rerun()

# --- Dynamic Notifications Container ---
if st.session_state.get("show_notifications", False):
    df_historical = get_historical_average()
    notifs = generate_notifications(df_market, df_historical)
    
    notif_items_html = ""
    for n in notifs:
        if n["type"] == "success":
            bg_color = "rgba(46, 204, 113, 0.1)"
            border_color = "#2ECC71"
        elif n["type"] == "warning":
            bg_color = "rgba(231, 76, 60, 0.1)"
            border_color = "#e74c3c"
        elif n["type"] == "reward":
            bg_color = "rgba(241, 196, 15, 0.1)"
            border_color = "#f1c40f"
        else:
            bg_color = "rgba(52, 152, 219, 0.1)"
            border_color = "#3498db"
            
        notif_items_html += f"""
        <div style='background: {bg_color}; 
                    border: 1px solid {border_color}; 
                    border-radius: 12px; 
                    padding: 12px; 
                    margin-bottom: 10px; 
                    display: flex; 
                    gap: 12px; 
                    align-items: flex-start;'>
            <span style='font-size: 1.25rem;'>{n['emoji']}</span>
            <div>
                <div style='font-weight: 700; color: #F8F9F9; font-size: 0.9rem; margin-bottom: 3px;'>{n['title']}</div>
                <div style='color: #cbd5e1; font-size: 0.8rem; line-height: 1.3;'>{n['message']}</div>
            </div>
        </div>
        """
        
    st.markdown(clean_html(f"""
        <div class='premium-card' style='padding: 16px; border-color: rgba(46, 204, 113, 0.4); margin-bottom: 20px;'>
            <div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;'>
                <h3 style='margin: 0; font-size: 1.1rem; color: #2ECC71;'>🔔 Bildirim Merkezi</h3>
                <span style='font-size: 0.8rem; color: #94a3b8; font-weight: 500;'>Tahminler & Analizler</span>
            </div>
            {notif_items_html}
        </div>
    """), unsafe_allow_html=True)
    
    if st.button("❌ Bildirimleri Kapat", key="close_notifications", use_container_width=True):
        st.session_state.show_notifications = False
        st.rerun()

st.markdown("<hr style='margin: 5px 0 20px 0; opacity: 0.15;'/>", unsafe_allow_html=True)

# --- Content Area ---
if current_page == "Dashboard":
    show_dashboard(df_market, live_status, data_source)
elif current_page == "Schedule":
    show_schedule(df_market)
elif current_page == "Impact":
    show_impact()
elif current_page == "Rewards":
    show_rewards()

# Render toast banner at the bottom of the screen, just above the bottom navigation
if show_banner:
    st.markdown(f"""
        <div style='background-color: rgba(46, 204, 113, 0.15); border: 1.5px solid #2ECC71; border-radius: 12px; padding: 12px 16px; margin-top: 20px; margin-bottom: 20px; display: flex; align-items: center; gap: 12px; box-shadow: 0 4px 12px rgba(46, 204, 113, 0.15);'>
            <span style='font-size: 1.3rem;'>🎉</span>
            <span style='color: #F8F9F9; font-weight: 600; font-size: 0.95rem;'>{banner_message}</span>
        </div>
    """, unsafe_allow_html=True)

# --- Bottom Navigation ---
st.markdown("<div style='height: 80px;'></div>", unsafe_allow_html=True) # Spacer

dashboard_svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"></rect><rect x="14" y="3" width="7" height="7"></rect><rect x="14" y="14" width="7" height="7"></rect><rect x="3" y="14" width="7" height="7"></rect></svg>'
schedule_svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg>'
impact_svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2C7.5 2 4 5.5 4 10c0 4.5 4 12 8 12 4 0 8-7.5 8-12 0-4.5-3.5-8-8-8z"></path><path d="M12 22v-6"></path></svg>'
rewards_svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="6" width="20" height="12" rx="2"></rect><circle cx="12" cy="12" r="2"></circle><path d="M6 12h.01M18 12h.01"></path></svg>'

nav_html = f"""
<div class="bottom-nav-container">
    <a href="{get_nav_url('Dashboard')}" target="_self" class="nav-item {'active' if current_page == 'Dashboard' else ''}">
        <div class="nav-icon">{dashboard_svg}</div>
        <span>Dashboard</span>
    </a>
    <a href="{get_nav_url('Schedule')}" target="_self" class="nav-item {'active' if current_page == 'Schedule' else ''}">
        <div class="nav-icon">{schedule_svg}</div>
        <span>Schedule</span>
    </a>
    <a href="{get_nav_url('Impact')}" target="_self" class="nav-item {'active' if current_page == 'Impact' else ''}">
        <div class="nav-icon">{impact_svg}</div>
        <span>Impact</span>
    </a>
    <a href="{get_nav_url('Rewards')}" target="_self" class="nav-item {'active' if current_page == 'Rewards' else ''}">
        <div class="nav-icon">{rewards_svg}</div>
        <span>Rewards</span>
    </a>
</div>
"""
# Use components.py clean_html to prevent code blocks display in navigation
st.markdown(clean_html(nav_html), unsafe_allow_html=True)
