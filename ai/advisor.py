import requests
import json
import re

class AIAdvisor:
    def __init__(self, model="llama3"):
        self.model = model
        self.url = "http://localhost:11434/api/generate"

    def extract_code(self, response_text):
        """
        AI yanıtı içerisindeki Python kod bloklarını Regex ile temiz bir şekilde ayıklar.
        """
        # Regex Açıklaması: ```python veya ``` ile başlayan, 
        # aradaki her şeyi (DOTALL sayesinde satır atlamaları dahil) alan 
        # ve ``` ile biten bloğu yakalar.
        code_block_pattern = r"```(?:python)?\s*(.*?)```"
        match = re.search(code_block_pattern, response_text, re.DOTALL)
        
        if match:
            # Sadece kod kısmını al ve başındaki/sonundaki boşlukları temizle
            return match.group(1).strip()
        
        # Eğer blok bulunamazsa AI'nın doğrudan kod döndüğünü varsayarak metni temizle
        return response_text.strip()

    def generate_recommendation(self, code_snippet, issues):
        """Ollama üzerinden Llama3'e bağlanarak analiz ve saf kod önerisi alır."""
        
        prompt = f"""
        Sen kıdemli bir yazılım mimarısın. Aşağıdaki Python kodunu ve belirtilen sorunları analiz et.
        
        SORUNLAR: {json.dumps(issues, indent=2)}
        KOD:
        {code_snippet}
        
        Lütfen şu formatta yanıt ver:
        1. SORUNUN ÖZETİ: (Neden düzeltilmeli?)
        2. DÜZELTİLMİŞ KOD: (Burada kodu mutlaka ```python ``` blokları içinde ver)
        3. ÖNERİ: (Gelecek için tavsiye)
        
        Yanıtlarını Türkçe olarak ver.
        """
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }

        try:
            response = requests.post(self.url, json=payload)
            if response.status_code == 200:
                full_response = response.json().get("response", "AI yanıt üretemedi.")
                
                # Regex ile saf kodu ayıkla
                clean_code = self.extract_code(full_response)
                
                # Dashboard'da kullanmak üzere bir sözlük (dict) dönüyoruz
                return {
                    "full_text": full_response,
                    "clean_code": clean_code
                }
            else:
                return {
                    "full_text": f"Hata: Ollama'ya bağlanılamadı (Kod: {response.status_code})",
                    "clean_code": ""
                }
        except Exception as e:
            return {
                "full_text": f"Bağlantı Hatası: Ollama çalışıyor mu? ({e})",
                "clean_code": ""
            }