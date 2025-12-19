import os
import json
from bandit.core import manager as bandit_manager
from bandit.core import config as bandit_config

class SecurityScanner:
    def __init__(self, file_path):
        """
        Analiz edilecek dosyanın yolunu alır.
        """
        self.file_path = file_path

    def scan(self):
        """
        Bandit kütüphanesini kullanarak kodu analiz eder ve güvenlik açıklarını döner.
        """
        try:
            # 1. Bandit yapılandırmasını (config) hazırla
            # Varsayılan ayarları kullanıyoruz
            b_conf = bandit_config.BanditConfig()
            
            # 2. Bandit Yöneticisini başlat
            # "screen" parametresi çıktıların terminale de basılmasını sağlar (opsiyonel)
            b_mgr = bandit_manager.BanditManager(b_conf, "screen")
            
            # 3. Dosyayı Bandit'e tanıt
            # Liste formatında dosya yollarını kabul eder
            if not os.path.exists(self.file_path):
                return [{"issue_text": "Dosya bulunamadı!", "severity": "ERROR", "line_no": 0}]
                
            b_mgr.discover_files([self.file_path])
            
            # 4. Testleri çalıştır
            b_mgr.run_tests()
            
            # 5. Sonuçları Bandit'in kendi nesne yapısından ayıkla ve listeye dönüştür
            results = []
            issues = b_mgr.get_issue_list()
            
            for issue in issues:
                results.append({
                    "issue_text": issue.text,
                    "severity": issue.severity,  # 'LOW', 'MEDIUM', 'HIGH'
                    "line_no": issue.lineno
                })
            
            return results

        except Exception as e:
            # Hata durumunda kullanıcıyı bilgilendir
            return [{"issue_text": f"Güvenlik taraması yapılamadı: {str(e)}", "severity": "DEBUG", "line_no": 0}]

# Manuel test için (Opsiyonel)
if __name__ == "__main__":
    scanner = SecurityScanner("test_code.py")
    print(scanner.scan())