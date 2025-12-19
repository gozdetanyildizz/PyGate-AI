from core.ast_parser import CodeParser
from core.metrics import QualityMetrics
from core.security import SecurityScanner
from ai.advisor import AIAdvisor

def start_quality_gate(target_file):
    print("🚀 Kalite Kapısı Analizi Başlıyor...\n")
    
    # 1. Kod Yapısını Çıkar
    parser = CodeParser(target_file)
    parser.parse()
    
    # 2. Karmaşıklık Ölç
    with open(target_file, "r") as f:
        content = f.read()
    metrics = QualityMetrics(content).calculate_complexity()
    
    # 3. Güvenlik Taraması Yap
    security = SecurityScanner(target_file).scan()
    
    # 4. Raporu Sun
    print("--- ÖZET RAPOR ---")
    print(f"Dosya: {target_file}")
    print(f"Toplam Fonksiyon: {len(metrics['complexity_score'])}")
    print(f"Güvenlik Açığı: {len(security)}")
    
    # main.py içindeki start_quality_gate fonksiyonunun son kısmı:

    # 5. AI Danışmanına Sor (Sadece riskli fonksiyonlar için)
    high_risk_functions = [f for f in metrics['complexity_score'] if f['risk_level'] == "High"]
    
    if high_risk_functions or security:
        print("\n🤖 Yerel AI (Llama3) Analiz Ediyor...")
        advisor = AIAdvisor()
        
        # Sadece ilk kritik fonksiyonu örnek olarak gönderelim
        if high_risk_functions:
            target_func = high_risk_functions[0]
            # Basit bir kod seçici (Geliştirilebilir)
            print(f"--- Öneri: {target_func['name']} fonksiyonu için ---")
            suggestion = advisor.generate_recommendation(content, target_func)
            print(suggestion)
            
if __name__ == "__main__":
    # Test etmek için bir dosya yolu ver
    start_quality_gate("core/ast_parser.py")