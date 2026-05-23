import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import textwrap

def clean_html(html_str):
    dedented = textwrap.dedent(html_str)
    # Strip each line and remove empty lines
    lines = [line.strip() for line in dedented.split("\n") if line.strip()]
    return "\n".join(lines)

def format_cost(cost_tl):
    if cost_tl < 1.0:
        return f"{cost_tl * 100:.0f} Kr"
    else:
        return f"{cost_tl:.2f} ₺"

def format_carbon(carbon_kg):
    if carbon_kg < 0.1:
        if carbon_kg < 0.001:
            return f"{carbon_kg * 1000:.2f} g"
        return f"{carbon_kg * 1000:.1f} g"
    else:
        return f"{carbon_kg:.1f} kg"


def apply_custom_css():
    st.markdown(clean_html("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500&family=Montserrat:wght@600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }
        
        h1, h2, h3, h4, h5, h6 {
            font-family: 'Montserrat', sans-serif !important;
        }

        /* Hide Streamlit branding and sidebars completely */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        [data-testid="collapsedControl"] { display: none !important; }
        [data-testid="stSidebar"] { display: none !important; }
        
        /* Mobile App Container Layout (Center the app on desktop) */
        .block-container {
            max-width: 480px !important;
            padding-top: 2rem !important;
            padding-bottom: 80px !important; /* Space for bottom nav */
            margin: 0 auto !important;
        }

        /* App Background - Eco Smart Palette */
        .stApp {
            background-color: #2C3E50 !important;
            color: #F8F9F9 !important;
        }

        /* Typography */
        h1, h2, h3 {
            color: #F8F9F9 !important;
            font-weight: 700;
        }
        
        .accent-text {
            color: #2ECC71 !important;
        }

        /* Metric Cards */
        div[data-testid="metric-container"] {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 16px;
            padding: 16px;
        }
        div[data-testid="metric-container"] label {
            color: #94a3b8 !important;
            font-size: 0.8rem !important;
        }
        div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
            color: #2ECC71 !important;
            font-size: 1.8rem !important;
            font-family: 'Montserrat', sans-serif;
            font-weight: 700;
        }

        /* Custom Content Cards */
        .premium-card, div[data-testid="stVerticalBlockBorderWrapper"] {
            background: #1E2B38 !important;
            border: 1px solid rgba(46, 204, 113, 0.15) !important;
            border-radius: 20px !important;
            padding: 20px !important;
            margin-bottom: 20px !important;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2) !important;
        }

        .alert-card {
            background: rgba(46, 204, 113, 0.1);
            border: 1px solid #2ECC71;
            border-radius: 16px;
            padding: 16px;
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 20px;
        }

        /* Primary Button */
        .stButton > button {
            background: #2ECC71 !important;
            color: #1E2B38 !important;
            border: none;
            border-radius: 12px;
            padding: 0.8rem !important;
            font-family: 'Montserrat', sans-serif;
            font-weight: 700;
            font-size: 1.1rem;
            width: 100%;
            transition: opacity 0.2s;
        }
        .stButton > button:hover {
            opacity: 0.9;
            color: #1E2B38 !important;
        }
        
        /* Secondary Outlined Button (For 'Aciliyetim Var' etc) */
        .secondary-btn > button {
            background: transparent !important;
            border: 1px solid rgba(255,255,255,0.2) !important;
            color: #94a3b8 !important;
            font-weight: 500;
            font-size: 0.9rem;
        }
        
        /* -------------------------------------
           Custom Pure HTML Bottom Nav
           ------------------------------------- */
        .bottom-nav-container {
            position: fixed;
            bottom: 0;
            left: 50%;
            transform: translateX(-50%);
            width: 100%;
            max-width: 480px;
            background: #1a2634;
            border-top: 1px solid rgba(255, 255, 255, 0.05);
            display: flex;
            justify-content: space-around;
            align-items: center;
            padding: 12px 10px 20px 10px;
            z-index: 9999;
        }
        
        .nav-item {
            display: flex;
            flex-direction: column;
            align-items: center;
            text-decoration: none;
            color: #94a3b8;
            gap: 4px;
            cursor: pointer;
            transition: all 0.2s ease;
        }
        
        .nav-item:hover {
            color: #F8F9F9;
        }
        
        .nav-item span {
            font-size: 0.75rem;
            font-weight: 500;
        }
        
        .nav-icon {
            width: 32px;
            height: 32px;
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.2s ease;
        }
        
        .nav-item.active {
            color: #2ECC71;
        }
        
        .nav-item.active span {
            font-weight: 700;
        }
        
        .nav-item.active .nav-icon {
            background: rgba(46, 204, 113, 0.15);
        }
        
        .nav-item svg {
            width: 20px;
            height: 20px;
        }
        
        /* Device Selector Buttons Styling */
        div[data-testid="stColumn"] button[data-testid="stBaseButton-primary"] {
            border: 2px solid #2ECC71 !important;
            background-color: rgba(46, 204, 113, 0.15) !important;
            color: #2ECC71 !important;
            box-shadow: 0 4px 12px rgba(46, 204, 113, 0.2) !important;
            font-weight: 700 !important;
            border-radius: 12px !important;
            padding: 0 5px !important;
            font-size: 0.95rem !important;
            width: 100% !important;
            height: 46px !important;
            box-sizing: border-box !important;
        }
        
        div[data-testid="stColumn"] button[data-testid="stBaseButton-secondary"] {
            border: 1px solid rgba(255,255,255,0.1) !important;
            background-color: #1E2B38 !important;
            color: #94a3b8 !important;
            font-weight: 500 !important;
            border-radius: 12px !important;
            padding: 0 5px !important;
            font-size: 0.95rem !important;
            width: 100% !important;
            height: 46px !important;
            box-sizing: border-box !important;
        }
    </style>
    """), unsafe_allow_html=True)

def apply_grid_pulse_css(ren_pct):
    if ren_pct >= 50:
        glow_color = "#064e3b" # Orman Yeşili
    elif ren_pct >= 35:
        glow_color = "#451a03" # Kehribar/Sarımsı
    else:
        glow_color = "#450a0a" # Koyu Kırmızı
        
    st.markdown(clean_html(f"""
    <style>
        .stApp {{
            background: linear-gradient(135deg, {glow_color} 0%, #020617 100%) !important;
            transition: background 1.5s ease-in-out;
        }}
    </style>
    """), unsafe_allow_html=True)

def render_sustainability_score(score):
    if score >= 60:
        color = "#10b981"
        emoji = "🏆"
        message = "Harika! Karbon ayak izini minimuma indirdiniz."
    elif score >= 40:
        color = "#f59e0b"
        emoji = "👍"
        message = "İyi bir seçim, ancak daha iyisi de olabilirdi."
    else:
        color = "#ef4444"
        emoji = "⚠️"
        message = "Şebeke fosil ağırlıklı, zorunlu değilse erteleyin."
        
    # HEX to RGB conversion for transparent background
    h = color.lstrip('#')
    rgb = tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
    
    st.markdown(clean_html(f"""
    <div style="background: rgba({rgb[0]}, {rgb[1]}, {rgb[2]}, 0.1); 
                border: 1px solid {color}; 
                border-radius: 12px; 
                padding: 15px; 
                margin-top: 15px; 
                text-align: center;">
        <h4 style="margin:0; color:{color}; font-size: 1.2rem;">{emoji} Yeşil Puan: {score:.0f}/100</h4>
        <p style="margin:5px 0 0 0; color:#cbd5e1; font-size: 0.95rem;">{message}</p>
    </div>
    """), unsafe_allow_html=True)

def render_proactive_alert(peak_green_hour, peak_green_pct):
    st.markdown(clean_html(f"""
    <div class="alert-card">
        <div style="font-size: 2rem;">💡</div>
        <div>
            <h4 style="margin: 0; color: #f8fafc; font-size: 1.1rem;">Otomatik Sistem Uyarısı</h4>
            <p style="margin: 4px 0 0 0; color: #cbd5e1; font-size: 0.95rem;">
                Uygulama bugün saat <b>{peak_green_hour}</b> için şebekede çok yüksek oranda (<b>%{peak_green_pct:.0f}</b>) yeşil enerji tespit etti. Akıllı zamanlama ile cihazlarınızı bu saate planlayarak şebekeyi yeşillendirebilirsiniz!
            </p>
        </div>
    </div>
    """), unsafe_allow_html=True)

def render_sidebar():
    st.sidebar.markdown("<h2 style='text-align: center; margin-bottom: 2rem;'>⚡ Ayarlar</h2>", unsafe_allow_html=True)
    device_type = st.sidebar.selectbox("Cihaz Türü", ["Elektrikli Araç (EA)", "Akıllı Telefon", "Beyaz Eşya"])

    if device_type == "Elektrikli Araç (EA)":
        capacity_kwh = st.sidebar.slider("Batarya Kapasitesi (kWh)", 40, 100, 60)
        charge_duration = st.sidebar.slider("Şarj Süresi (Saat)", 1, 8, 4)
    elif device_type == "Akıllı Telefon":
        capacity_kwh = 0.015 
        charge_duration = 1
    else:
        capacity_kwh = 1.5 
        charge_duration = 2
        
    return capacity_kwh, charge_duration

def render_donut_chart(ren_pct, fos_pct):
    fig = px.pie(
        names=["Yenilenebilir", "Fosil Yakıt"],
        values=[ren_pct, fos_pct],
        hole=0.7,
        color_discrete_sequence=["#10b981", "#ef4444"]
    )
    fig.update_traces(
        textinfo='percent',
        textfont_size=16,
        textfont_color='white',
        hoverinfo='label+percent',
        marker=dict(line=dict(color='#020617', width=3)),
        sort=False
    )
    fig.update_layout(
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5, font=dict(color="#cbd5e1")),
        margin=dict(t=20, b=0, l=0, r=0), 
        paper_bgcolor='rgba(0,0,0,0)', 
        plot_bgcolor='rgba(0,0,0,0)',
        dragmode=False,
        annotations=[dict(text=f"{ren_pct:.0f}%<br>Yeşil", x=0.5, y=0.5, font_size=24, font_color="#10b981", showarrow=False)]
    )
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

def render_trend_chart(df_market, best_start_idx, charge_duration):
    st.markdown("<h3 style='margin-top:2rem; font-size:1.3rem; text-align: center;'>📊 24 Saatlik Yeşil Enerji ve Fiyat Trendi</h3>", unsafe_allow_html=True)
    
    fig = go.Figure()

    # Fiyat Çizgisi (Mavi/Mor)
    fig.add_trace(go.Scatter(
        x=df_market['Saat'], 
        y=df_market['Fiyat (TL/MWh)'],
        name="Fiyat (TL/MWh)",
        line=dict(color="#6366f1", width=3, shape='spline'),
        yaxis="y1"
    ))

    # Yenilenebilir Oran Alanı (Yeşil)
    fig.add_trace(go.Scatter(
        x=df_market['Saat'], 
        y=df_market['Yenilenebilir_Oran'],
        name="Yeşil Enerji (%)",
        line=dict(color="#10b981", width=3, shape='spline'),
        fill='tozeroy',
        fillcolor='rgba(16, 185, 129, 0.1)',
        yaxis="y2"
    ))

    # Vurgu Kutusu (Green Window)
    start_hour = df_market['Saat'].iloc[best_start_idx]
    end_idx = min(best_start_idx + charge_duration, len(df_market) - 1)
    end_hour = df_market['Saat'].iloc[end_idx]
    
    # Eger charge_duration 1 ise baslangic ve bitis ayni olacak, bu durumda bitisi 1 saat sonraya itelim
    if start_hour == end_hour and end_idx < len(df_market) - 1:
        end_hour = df_market['Saat'].iloc[end_idx + 1]

    fig.add_vrect(
        x0=start_hour, x1=end_hour,
        fillcolor="rgba(16, 185, 129, 0.3)", opacity=0.5,
        layer="below", line_width=2, line_color="#10b981",
        annotation_text="🟢 Şarj Aralığı", annotation_position="top left",
        annotation_font_size=14, annotation_font_color="#10b981"
    )

    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="bottom", y=1.1, xanchor="right", x=1, font=dict(color="#cbd5e1")),
        margin=dict(l=0, r=0, t=10, b=0),
        dragmode=False,
        xaxis=dict(showgrid=False, color="#94a3b8", fixedrange=True),
        yaxis=dict(
            title=dict(text="Fiyat (TL/MWh)", font=dict(color="#6366f1")),
            tickfont=dict(color="#6366f1"),
            showgrid=True, gridcolor="rgba(255,255,255,0.05)", fixedrange=True
        ),
        yaxis2=dict(
            title=dict(text="Yeşil Enerji (%)", font=dict(color="#10b981")),
            tickfont=dict(color="#10b981"),
            overlaying="y",
            side="right",
            range=[0, 100],
            showgrid=False, fixedrange=True
        )
    )
    
    fig.update_xaxes(showspikes=True, spikecolor="gray", spikesnap="cursor", spikemode="across")
    
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

def render_device_selector():
    current_device = st.session_state.device
    col1, col2, col3 = st.columns(3)
    
    with col1:
        is_active = (current_device == "EV Şarj")
        btn_type = "primary" if is_active else "secondary"
        if st.button("🚗 Araba", key="selector_ev", type=btn_type, use_container_width=True):
            st.session_state.device = "EV Şarj"
            st.rerun()
            
    with col2:
        is_active = (current_device == "Telefon")
        btn_type = "primary" if is_active else "secondary"
        if st.button("📱 Telefon", key="selector_phone", type=btn_type, use_container_width=True):
            st.session_state.device = "Telefon"
            st.rerun()
            
    with col3:
        is_active = (current_device == "Bilgisayar")
        btn_type = "primary" if is_active else "secondary"
        if st.button("💻 Laptop", key="selector_computer", type=btn_type, use_container_width=True):
            st.session_state.device = "Bilgisayar"
            st.rerun()
