# 🛡️ PyGate AI: Akıllı Kod Kalite Kapısı (AI-Powered Quality Gate)

PyGate AI; Python projeleri için statik analiz, güvenlik taraması ve yerel yapay zeka (LLM) destekli otomatik iyileştirme sunan kapsamlı bir **DevSecOps** aracıdır.

[Image of a software development lifecycle with an AI-powered security gate]

## 🌟 Öne Çıkan Özellikler

- **Gelişmiş Metrik Analizi:** AST (Abstract Syntax Tree) kullanarak fonksiyon bazlı Cyclomatic Complexity hesaplama.
- **Güvenlik Denetimi:** Bandit kütüphanesi entegrasyonu ile SQL Injection, Hardcoded Credentials ve Insecure Process taraması.
- **Yerel AI Danışmanı:** Llama3 (Ollama) üzerinden çalışan, kod gizliliğini ihlal etmeyen akıllı öneri sistemi.
- **Side-by-Side Diff View:** Mevcut kod ile AI önerisini yan yana karşılaştırma ve satır bazlı renklendirme.
- **Tek Tıkla İyileştirme (Apply Fix):** AI önerilerini doğrudan kaynak koda uygulama yeteneği.
- **Dinamik Eşik Yönetimi:** Kullanıcı tanımlı karmaşıklık sınırlarına göre anlık "Geçti/Kaldı" (Quality Gate) kararı.

## 🚀 Kurulum

### Gereksinimler
- Python 3.9+
- [Ollama](https://ollama.ai/) (Llama3 modelinin yüklü olması gerekir: `ollama pull llama3`)

### Adımlar
1. Depoyu klonlayın:
   ```bash
   git clone [https://github.com/kullaniciadi/PyGate-AI.git](https://github.com/kullaniciadi/PyGate-AI.git)
   cd PyGate-AI

Gerekli kütüphaneleri kurun:

pip install streamlit plotly pandas bandit fpdf pbr

Uygulamayı başlatın:

streamlit run app.py