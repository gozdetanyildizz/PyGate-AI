import streamlit as st
import plotly.express as px
import pandas as pd
import difflib
from core.ast_parser import CodeParser
from core.metrics import QualityMetrics
from core.security import SecurityScanner
from ai.advisor import AIAdvisor
from fpdf import FPDF

st.set_page_config(page_title="PyGate AI", layout="wide")

# Başlık ve Açıklama
st.title("🛡️ PyGate AI: Akıllı Kalite Kapısı")
st.markdown("Python kodunuzun güvenliğini ve karmaşıklığını analiz edin, AI desteğiyle iyileştirin.")

# Yan Panel
with st.sidebar:
    st.header("⚙️ Ayarlar")
    complexity_limit = st.slider("Karmaşıklık Sınırı", 5, 20, 10)
    uploaded_file = st.file_uploader("Bir Python dosyası yükleyin", type=["py"])

if uploaded_file:
    content = uploaded_file.getvalue().decode("utf-8")
    # Dosyayı geçici olarak kaydet
    target_path = "temp_target.py"
    with open(target_path, "w", encoding="utf-8") as f:
        f.write(content)

    # --- ANALİZ MOTORLARI ---
    parser = CodeParser(target_path)
    parser.parse()
    metrics = QualityMetrics(content).calculate_complexity()
    security = SecurityScanner(target_path).scan()

    # --- DİNAMİK HESAPLAMALAR ---
    current_high_risks = [f for f in metrics['complexity_score'] if f['complexity'] > complexity_limit]
    high_risk_count = len(current_high_risks)
    security_count = len(security)
    gate_passed = high_risk_count == 0 and security_count == 0

    # --- GÖRSEL GERİ BİLDİRİM ---
    st.divider()
    if gate_passed:
        st.success("### ✅ KALİTE KAPISINDAN GEÇTİ (PASSED)")
        st.balloons()
    else:
        st.error("### ❌ KALİTE KAPISINA TAKILDI (FAILED)")
        c_w1, c_w2 = st.columns(2)
        with c_w1:
            if high_risk_count > 0:
                st.warning(f"⚠️ {high_risk_count} fonksiyon sınırı ({complexity_limit}) aştı.")
        with c_w2:
            if security_count > 0:
                st.warning(f"🔒 {security_count} güvenlik açığı bulundu.")

    # --- ÖZET METRİKLER ---
    m1, m2, m3 = st.columns(3)
    m1.metric("Toplam Fonksiyon", len(metrics['complexity_score']))
    m2.metric("Güvenlik Uyarıları", security_count)
    m3.metric(f"Kritik Risk (>{complexity_limit})", high_risk_count)

    # --- GRAFİKLER ---
    st.divider()
    g1, g2 = st.columns(2)
    df = pd.DataFrame(metrics['complexity_score'])
    
    with g1:
        st.subheader("📊 Karmaşıklık Dağılımı")
        if not df.empty:
            fig_bar = px.bar(df, x='name', y='complexity', color='risk_level',
                             color_discrete_map={'Low': '#00CC96', 'Medium': '#FFA15A', 'High': '#EF553B'})
            st.plotly_chart(fig_bar, use_container_width=True)

    with g2:
        st.subheader("🎯 Risk Oranları")
        if not df.empty:
            risk_data = df['risk_level'].value_counts().reset_index()
            fig_pie = px.pie(risk_data, values='count', names='risk_level', hole=0.4,
                             color='risk_level', color_discrete_map={'Low': '#00CC96', 'Medium': '#FFA15A', 'High': '#EF553B'})
            st.plotly_chart(fig_pie, use_container_width=True)

    # --- AI ÖNERİLERİ VE DIFF VIEW ---
    st.divider()
    st.subheader("🤖 AI Danışman ve Akıllı Düzeltme")
    
    col_ai1, col_ai2 = st.columns([1, 1])

    with col_ai1:
        if st.button("✨ AI Önerisi ve Kod Düzeltme Oluştur"):
            with st.spinner("Llama3 analiz ediyor ve kodu iyileştiriyor..."):
                advisor = AIAdvisor()
                result = advisor.generate_recommendation(content, metrics['complexity_score'])
                
                # Yanıtları session_state'e sakla
                st.session_state['ai_full_text'] = result['full_text']
                st.session_state['ai_clean_code'] = result['clean_code']

    if 'ai_full_text' in st.session_state:
        st.info("💡 AI Önerisi Özeti")
        st.write(st.session_state['ai_full_text'])

        # --- DIFF VIEW (KARŞILAŞTIRMA) ---
        st.markdown("#### 🔄 Kod Karşılaştırma (Mevcut vs AI Önerisi)")
        
        diff = difflib.ndiff(
            content.splitlines(keepends=True), 
            st.session_state['ai_clean_code'].splitlines(keepends=True)
        )

        # Farkları görselleştir
        diff_output = ""
        for line in diff:
            if line.startswith('+ '):
                diff_output += f"<div style='color: #28a745; background-color: #e6ffed;'>{line}</div>"
            elif line.startswith('- '):
                diff_output += f"<div style='color: #d73a49; background-color: #ffeef0;'>{line}</div>"
            elif line.startswith('? '):
                continue
            else:
                diff_output += f"<div>{line}</div>"
        
        st.markdown(f"<div style='font-family: monospace; border: 1px solid #ddd; padding: 10px; border-radius: 5px; height: 300px; overflow-y: scroll;'>{diff_output}</div>", unsafe_allow_html=True)

        # APPLY FIX
        if st.button("✅ Düzeltmeyi Uygula (Dosyayı Güncelle)"):
            with open(target_path, "w", encoding="utf-8") as f:
                f.write(st.session_state['ai_clean_code'])
            st.success("Kod başarıyla güncellendi! Lütfen yeni sonuçlar için dosyayı yeniden yükleyin.")
            st.balloons()

    # --- RAPORLAMA ---
    st.divider()
    if st.button("📄 Analiz Raporunu PDF Olarak İndir"):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(200, 10, txt="PyGate AI Analiz Raporu", ln=True, align='C')
        pdf.ln(10)
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, txt=f"Durum: {'GECTI' if gate_passed else 'KALDI'}", ln=True)
        pdf.cell(200, 10, txt=f"Kritik Fonksiyon Sayisi: {high_risk_count}", ln=True)
        pdf.cell(200, 10, txt=f"Guvenlik Acigi Sayisi: {security_count}", ln=True)
        
        pdf_output = pdf.output(dest='S').encode('latin-1')
        st.download_button(label="📥 PDF Kaydet", data=pdf_output, file_name="analiz_raporu.pdf", mime="application/pdf")

else:
    st.info("Analiz için lütfen yan menüden bir Python dosyası yükleyin.")