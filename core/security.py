import os
import json
import subprocess
from bandit.core import manager as bandit_manager
from bandit.core import config as bandit_config

class SecurityScanner:
    def __init__(self, file_path):
        """
        Analiz edilecek dosyanın veya requirements.txt yolunu alır.
        """
        self.file_path = file_path

    def scan(self):
        """
        Tüm güvenlik motorlarını (Bandit, Secret Detection, Safety) çalıştırır.
        """
        all_issues = []

        # 1. Dosya varlık kontrolü
        if not os.path.exists(self.file_path):
            return [{"issue_text": "Dosya bulunamadı!", "severity": "ERROR", "line_no": 0}]

        # 2. Motorları Çalıştır
        # Eğer yüklenen dosya bir requirements dosyası ise sadece Safety çalıştır
        if self.file_path.endswith(".txt"):
            all_issues.extend(self.run_safety_check())
        else:
            # Normal python dosyası ise Bandit ve Secret Detection çalıştır
            all_issues.extend(self.run_bandit())
            all_issues.extend(self.run_detect_secrets())
            
        return all_issues

    def run_bandit(self):
        """Bandit ile statik kod analizi yapar."""
        try:
            b_conf = bandit_config.BanditConfig()
            b_mgr = bandit_manager.BanditManager(b_conf, "screen")
            b_mgr.discover_files([self.file_path])
            b_mgr.run_tests()
            
            results = []
            for issue in b_mgr.get_issue_list():
                results.append({
                    "issue_text": f"KOD GÜVENLİĞİ: {issue.text}",
                    "severity": issue.severity,
                    "line_no": issue.lineno
                })
            return results
        except Exception as e:
            return [{"issue_text": f"Bandit Hatası: {str(e)}", "severity": "DEBUG", "line_no": 0}]

    def run_detect_secrets(self):
        """Kod içindeki unutulmuş API anahtarlarını ve şifreleri tarar."""
        try:
            # detect-secrets scan komutunu çalıştır
            result = subprocess.run(
                ["detect-secrets", "scan", self.file_path],
                capture_output=True, text=True, shell=True
            )
            
            if not result.stdout:
                return []

            data = json.loads(result.stdout)
            secrets = []
            
            # Sonuçları ayıkla
            for file_path, found_secrets in data.get("results", {}).items():
                for s in found_secrets:
                    secrets.append({
                        "issue_text": f"KRİTİK VERİ İFŞASI: {s['type']} tespit edildi!",
                        "severity": "HIGH",
                        "line_no": s['line_number']
                    })
            return secrets
        except Exception as e:
            # detect-secrets kurulu değilse veya hata verirse boş dön
            return []

    def run_safety_check(self):
        """Requirements.txt içindeki kütüphane açıklarını (CVE) tarar."""
        try:
            # safety check komutunu JSON formatında çalıştır
            result = subprocess.run(
                ["safety", "check", "-r", self.file_path, "--json"],
                capture_output=True, text=True, shell=True
            )
            
            if not result.stdout:
                return []

            data = json.loads(result.stdout)
            vulnerabilities = []
            
            for v in data:
                # safety JSON çıktısına göre verileri eşle
                vulnerabilities.append({
                    "issue_text": f"GÜVENSİZ KÜTÜPHANE: {v[0]} paketi riskli! (CVE: {v[4]})",
                    "severity": "CRITICAL",
                    "line_no": "Requirements"
                })
            return vulnerabilities
        except Exception:
            return []

# Manuel test için
if __name__ == "__main__":
    # Test için bir python dosyası veya requirements.txt yolu verin
    scanner = SecurityScanner("temp_target.py")
    print(scanner.scan())