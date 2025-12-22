import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import difflib
import os
import networkx as nx
from core.ast_parser import CodeParser
from core.metrics import QualityMetrics
from core.security import SecurityScanner
from core.quality import QualityEngine 
from ai.advisor import AIAdvisor
from fpdf import FPDF

# 1. Sayfa Konfigürasyonu
st.set_page_config(page_title="PyGate AI", layout="wide", page_icon="🛡️")

# --- GELİŞTİRİLMİŞ ÖZEL CSS ---
st.markdown("""
    <style>
    .stTabs [data-baseweb="tab-list"] {
        gap: 20px;
        width: 100%;
        padding: 10px 0px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 80px;
        background-color: #1e2130;
        border-radius: 15px;
        gap: 15px;
        flex: 1;
        display: flex;
        justify-content: center;
        align-items: center;
        border: 1px solid #3d4156;
        transition: all 0.3s ease;
    }
    .stTabs [data-baseweb="tab"] p {
        font-size: 24px !important;
        font-weight: 800 !important;
        color: #ffffff !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #636EFA !important;
        border-color: #ffffff !important;
        box-shadow: 0px 4px 15px rgba(99, 110, 250, 0.4);
    }
    .stTabs [aria-selected="true"] p {
        color: #ffffff !important;
    }
    [data-testid="stMetricValue"] {
        font-size: 38px !important;
        font-weight: 700;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🛡️ PyGate AI: Akıllı Kalite Kapısı")
st.markdown("Python projeleriniz için profesyonel güvenlik, kalite ve mimari denetim platformu.")

# --- SIDEBAR: PROJE GEZGİNİ ---
with st.sidebar:
    st.header("📂 Proje Gezgini")
    uploaded_files = st.file_uploader(
        "Dosyaları topluca sürükleyin (Python veya Requirements)", 
        accept_multiple_files=True,
        type=["py", "txt"]
    )
    
    selected_file_name = None
    file_map = {}

    if uploaded_files:
        for uploaded_file in uploaded_files:
            file_map[uploaded_file.name] = uploaded_file
        
        st.write("---")
        st.subheader("📄 Dosya Listesi")
        file_list = sorted(list(file_map.keys()))
        selected_file_name = st.selectbox("Analiz edilecek dosyayı seçin:", file_list)
        
        st.divider()
        st.header("⚙️ Ayarlar")
        complexity_limit = st.slider("Karmaşıklık Sınırı (Threshold)", 5, 20, 10)
    else:
        st.info("💡 Başlamak için proje dosyalarınızı buraya yükleyin.")

# --- ANA ANALİZ AKIŞI ---
if selected_file_name:
    current_file = file_map[selected_file_name]
    content = current_file.getvalue().decode("utf-8")
    
    target_path = "temp_target.py" if selected_file_name.endswith(".py") else "requirements.txt"
    with open(target_path, "w", encoding="utf-8") as f:
        f.write(content)

    security = SecurityScanner(target_path).scan()
    q_engine = QualityEngine()
    
    code_smells = q_engine.detect_code_smells(content)
    duplicates = q_engine.detect_duplication(file_map)
    edges = q_engine.build_dependency_graph(file_map)
    
    metrics_data = None
    if selected_file_name.endswith(".py"):
        m_engine = QualityMetrics(content)
        metrics_data = m_engine.calculate_complexity()

    # Verileri Hazırla
    high_risk_count = metrics_data['risk_summary']['high_risk_count'] if metrics_data else 0
    security_count = len(security)
    smell_count = len(code_smells)

    # --- ÜST PANEL DURUM BİLGİSİ ---
    st.markdown(f"## 📋 Rapor: {selected_file_name}")
    c_st1, c_st2, c_st3 = st.columns(3)
    
    if high_risk_count > 0: c_st1.warning(f"⚠️ {high_risk_count} Karmaşık Fonksiyon")
    else: c_st1.success("✅ Karmaşıklık Uygun")

    if security_count > 0: c_st2.error(f"🔒 {security_count} Güvenlik Riski")
    else: c_st2.success("✅ Güvenlik Temiz")

    if smell_count > 0: c_st3.info(f"☣️ {smell_count} Kod Kokusu")
    else: c_st3.success("✅ Tasarım Temiz")

    # --- SEKMELER ---
    tab_summary, tab_security, tab_quality, tab_architecture = st.tabs([
        "📊 ÖZET RAPOR", "🛡️ GÜVENLİK", "💎 KALİTE", "🕸️ MİMARİ"
    ])

    with tab_summary:
        st.markdown("###")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Dosya", selected_file_name)
        m2.metric("Güvenlik", security_count, delta=security_count, delta_color="inverse")
        m3.metric("Smells", smell_count, delta=smell_count, delta_color="inverse")
        m4.metric("Kritik Kod", high_risk_count if metrics_data else "0", delta=high_risk_count, delta_color="inverse")
        
        st.divider()
        st.subheader("🚀 AI Danışman & Hızlı Çözüm")
        if st.button("🤖 Kodumu Analiz Et ve Düzelt"):
            with st.spinner("AI analiz ediyor..."):
                advisor = AIAdvisor()
                result = advisor.generate_recommendation(content, metrics_data['complexity_score'] if metrics_data else [])
                st.session_state['ai_text'] = result['full_text']
                st.session_state['ai_code'] = result['clean_code']

        if 'ai_text' in st.session_state:
            st.info(st.session_state['ai_text'])

    with tab_security:
        st.subheader("🛡️ Tespit Edilen Güvenlik Riskleri")
        if security_count > 0:
            sec_df = pd.DataFrame(security).rename(columns={"issue_text": "Risk Tanımı", "severity": "Seviye", "line_no": "Satır"})
            st.dataframe(sec_df, use_container_width=True, hide_index=True)
        else:
            st.success("Güvenlik açığı bulunamadı.")

    with tab_quality:
        # Kod Kokuları Bölümü
        st.subheader("☣️ Kod Kokuları")
        if code_smells:
            st.dataframe(pd.DataFrame(code_smells), use_container_width=True, hide_index=True)
        else:
            st.info("Kod tasarımı temiz görünüyor.")

        st.divider()
        
        # Kopya Kodlar (DRY) Bölümü - Daha geniş ve anlaşılır yapı
        st.subheader("👯 Kopya Kodlar (DRY)")
        if duplicates:
            df_dup = pd.DataFrame(duplicates)
            st.dataframe(df_dup, use_container_width=True, hide_index=True)
            
            # Detaylı inceleme için expander
            with st.expander("🔍 Kopya İçerikleri Detaylı Karşılaştır", expanded=False):
                for idx, dup in enumerate(duplicates):
                    st.markdown(f"**Eşleşme {idx+1}:** `{dup['Dosya A']}` ↔ `{dup['Dosya B']}` ({dup['Önem Derecesi']})")
                    c1, c2 = st.columns(2)
                    c1.caption(f"Dosya A Konum: {dup['Konum'].split('↔')[0]}")
                    c2.caption(f"Dosya B Konum: {dup['Konum'].split('↔')[1]}")
                    st.code(dup['İçerik'], language='python')
                    st.divider()
        else:
            st.success("✅ Projenizde yapısal kopya kod bloğu bulunamadı.")

        if metrics_data:
            st.divider()
            st.subheader("📊 Karmaşıklık Analizi")
            g1, g2 = st.columns(2)
            df_m = pd.DataFrame(metrics_data['complexity_score'])
            g1.plotly_chart(px.bar(df_m, x='name', y='complexity', color='risk_level', 
                                 title="Fonksiyonel Karmaşıklık",
                                 color_discrete_map={'Low': '#00CC96', 'Medium': '#FFA15A', 'High': '#EF553B'}), use_container_width=True)
            g2.plotly_chart(px.pie(df_m, names='risk_level', hole=0.4, title="Genel Risk Oranları"), use_container_width=True)

    with tab_architecture:
        st.subheader("🕸️ Mimari Bağımlılık Haritası")
        if len(edges) > 0:
            G = nx.DiGraph()
            for edge in edges: G.add_edge(edge['Kaynak'], edge['Hedef'])
            pos = nx.spring_layout(G, k=0.6)
            
            edge_x, edge_y = [], []
            for edge in G.edges():
                x0, y0 = pos[edge[0]]; x1, y1 = pos[edge[1]]
                edge_x.extend([x0, x1, None]); edge_y.extend([y0, y1, None])

            node_x, node_y, node_text = [], [], []
            for node in G.nodes():
                x, y = pos[node]
                node_x.append(x); node_y.append(y); node_text.append(node)

            fig = go.Figure(data=[
                go.Scatter(x=edge_x, y=edge_y, line=dict(width=1, color='#888'), hoverinfo='none', mode='lines'),
                go.Scatter(x=node_x, y=node_y, mode='markers+text', text=node_text, textposition="top center", 
                           marker=dict(size=30, color='#636EFA', line_width=2))
            ])
            fig.update_layout(showlegend=False, template="plotly_dark", height=600)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Bağımlılık bulunamadı.")

    st.divider()
    if st.button("📄 Detaylı Analiz Raporunu İndir (PDF)"):
        st.write("PDF Hazırlanıyor...")

else:
    st.info("💡 Analiz için proje dosyalarını yükleyin.")