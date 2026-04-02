import streamlit as st
import plotly.graph_objects as go
import os, sys, threading, time, subprocess, re, difflib
from src.predict import predict_email

# --- 1. KONFİQURASİYA VƏ STİL ---
st.set_page_config(page_title="AI Phishing Guard Pro v2.5", page_icon="🛡️", layout="centered")

st.markdown("""
    <style>
    /* GitHub Dark Estetikası */
    .stApp { background-color: #0d1117; }
    h1 { color: #58a6ff !important; text-align: center; font-family: 'Orbitron', sans-serif; margin-bottom: 0; }
    .stTextArea textarea { background-color: #161b22 !important; color: #c9d1d9 !important; border: 1px solid #30363d !important; border-radius: 12px; font-family: 'Consolas', monospace; }
    
    /* Kart Dizaynları */
    .res-card { padding: 25px; border-radius: 15px; border: 1px solid #30363d; margin: 20px 0; animation: fadeIn 0.5s; }
    .danger-bg { background: rgba(248, 81, 73, 0.05); border-left: 5px solid #f85149; }
    .warning-bg { background: rgba(210, 153, 34, 0.05); border-left: 5px solid #d29922; }
    .safe-bg { background: rgba(63, 185, 80, 0.05); border-left: 5px solid #3fb950; }
    
    @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }

    .stButton>button { border-radius: 8px; height: 3.5em; font-weight: bold; width: 100%; transition: 0.3s; }
    .predict-btn button { background: linear-gradient(135deg, #1f6feb 0%, #388bfd 100%) !important; color: white !important; border: none !important; }
    .predict-btn button:hover { transform: scale(1.02); box-shadow: 0 4px 15px rgba(56, 139, 253, 0.3); }
    </style>
    """, unsafe_allow_html=True)

# --- 2. ANALİTİK FUNKSİYA ---
def advanced_check(text):
    text = text.lower()
    official_domains = ["google.com", "zoom.us", "microsoft.com", "linkedin.com", "github.com", "paypal.com", "apple.com", "bankofamerica.com"]
    links = re.findall(r'https?://(?:www\.)?([a-zA-Z0-9.-]+)', text)
    
    is_danger = False
    reasons = []

    # Typosquatting 
    for link in links:
        if link in official_domains: continue
        for official in official_domains:
            similarity = difflib.SequenceMatcher(None, link, official).ratio()
            if 0.75 <= similarity < 1.0:
                is_danger = True
                reasons.append(f"🔴 Domen təqlidi: '{link}' ('{official}' oxşarı)")
                break


    keywords = ["urgent", "locked", "verify", "password", "suspended", "login", "bank", "account", "immediately"]
    triggered = [w for w in keywords if w in text]
    if triggered and not any(d in text for d in official_domains):
        is_danger = True
        for w in triggered: reasons.append(f"⚠️ Təhlükəli açar söz: '{w}'")

    return is_danger, list(set(reasons))

# UI
def main_ui():
    if 'is_admin' not in st.session_state: st.session_state.is_admin = False

    with st.sidebar:
        st.markdown("### 🔐 Security Console")
        if not st.session_state.is_admin:
            user = st.text_input("Admin ID:")
            pw = st.text_input("Password:", type="password")
            if st.button("Authorize"):
                if user == "admin" and pw == "12345":
                    st.session_state.is_admin = True
                    st.rerun()
                else: st.error("Giriş rədd edildi.")
        else:
            st.success("Admin: Authorized ✅")
            if st.button("De-authorize"):
                st.session_state.is_admin = False
                st.rerun()
        
        st.divider()
        st.caption("Engine: v2.5 Pro\nStatus: Operational 🟢")

    st.markdown("<h1>🛡️ PHISHING DETECTOR</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #8b949e; margin-bottom: 20px;'>Hybrid Intelligence & Neural Threat Analysis</p>", unsafe_allow_html=True)

    # Email Girişi
    email_content = st.text_area("📧 Email Məzmunu:", placeholder="Analiz olunacaq mətni bura yapışdırın...", height=230, label_visibility="collapsed")

    col1, col2 = st.columns([4, 1])
    with col1:
        st.markdown('<div class="predict-btn">', unsafe_allow_html=True)
        predict_btn = st.button("🔍 SİSTEMİ ANALİZ ET")
        st.markdown('</div>', unsafe_allow_html=True)


    if predict_btn:
        if email_content.strip():
            with st.spinner('🤖 Süni İntellekt daxili strukturu təhlil edir...'):
                is_suspicious, reasons = advanced_check(email_content)
                try:
                    ai_result = predict_email(email_content)
                except:
                    ai_result = "AI Model Error: Engine unreachable."

                # Skorlama Məntiqi
                score = 92 if is_suspicious else (65 if "SAXTA" in ai_result.upper() or "🚨" in ai_result else 12)


                fig = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = score,
                    number = {'suffix': "%", 'font': {'size': 40, 'color': 'white'}},
                    gauge = {
                        'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#30363d"},
                        'bar': {'color': "#f85149" if score > 50 else "#3fb950"},
                        'bgcolor': "#161b22",
                        'borderwidth': 2,
                        'bordercolor': "#30363d",
                        'steps': [
                            {'range': [0, 35], 'color': 'rgba(63, 185, 80, 0.2)'},
                            {'range': [35, 70], 'color': 'rgba(210, 153, 34, 0.2)'},
                            {'range': [70, 100], 'color': 'rgba(248, 81, 73, 0.2)'}]
                    }
                ))
                fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', height=280, margin=dict(t=30, b=0))
                st.plotly_chart(fig, use_container_width=True)

                # Nəticə Kartları
                if is_suspicious:
                    st.markdown(f'''
                        <div class="res-card danger-bg">
                            <h2 style="color:#f85149; margin:0;">🚨 KRİTİK RİSK AŞKARLANDI</h2>
                            <p style="margin:15px 0 5px 0;"><b>Texniki Təhdidlər:</b></p>
                            <ul style="color:#f85149;">{"".join([f"<li>{r}</li>" for r in reasons])}</ul>
                            <div style="border-top: 1px solid rgba(248,81,73,0.2); padding-top:15px; margin-top:15px;">
                                <p style="font-size:0.95em;"><b>Süni İntellekt Hesabatı:</b> {ai_result}</p>
                            </div>
                        </div>
                    ''', unsafe_allow_html=True)
                elif score > 40:
                    st.markdown(f'''
                        <div class="res-card warning-bg">
                            <h2 style="color:#d29922; margin:0;">⚠️ ŞÜBHƏLİ MANİPULYASİYA</h2>
                            <p style="margin-top:10px;">Sərt filtr risk tapmadı, lakin AI mətndə sosial mühəndislik əlamətləri görür.</p>
                            <p style="font-weight:bold; color:#d29922;">{ai_result}</p>
                        </div>
                    ''', unsafe_allow_html=True)
                else:
                    st.markdown(f'''
                        <div class="res-card safe-bg">
                            <h2 style="color:#3fb950; margin:0;">✅ TƏHLÜKƏSİZ SİNYAL</h2>
                            <p style="margin-top:10px;">Sistem hər hansı anomaliya aşkar etmədi. Göndərən etibarlı görünür.</p>
                            <p style="font-size:0.85em; opacity:0.8;">{ai_result}</p>
                        </div>
                    ''', unsafe_allow_html=True)
        else:
            st.warning("⚠️ Zəhmət olmasa email mətnini daxil edin.")

    # Model Update Logic
    if st.session_state.is_admin and st.sidebar.button("🔄 Hot-fix Model Update"):
        with st.sidebar:
            try:
                subprocess.run([sys.executable, "-m", "src.train"], check=True, env={**os.environ, "PYTHONPATH": os.getcwd()})
                st.toast("Database Synced!", icon="✅")
            except: st.error("Sync Error!")

if __name__ == "__main__":
    main_ui()