from radon.visitors import ComplexityVisitor
import ast

class QualityMetrics:
    def __init__(self, content):
        self.content = content
        self.results = {
            "complexity_score": [],
            "maintainability_index": 0,
            "risk_summary": {"high_risk_count": 0, "medium_risk_count": 0}
        }

    def calculate_complexity(self):
        """Her bir fonksiyonun döngüsel karmaşıklığını hesaplar."""
        visitor = ComplexityVisitor.from_code(self.content)
        
        for func in visitor.functions:
            # Karmaşıklık seviyesini belirle
            # 1-5: Düşük (İyi), 6-10: Orta, 11+: Yüksek (Riskli)
            risk = "Low"
            if func.complexity > 10:
                risk = "High"
                self.results["risk_summary"]["high_risk_count"] += 1
            elif func.complexity > 5:
                risk = "Medium"
                self.results["risk_summary"]["medium_risk_count"] += 1

            self.results["complexity_score"].append({
                "name": func.name,
                "complexity": func.complexity,
                "risk_level": risk,
                "lineno": func.lineno
            })
        
        return self.results

# Test amaçlı basit kullanım
if __name__ == "__main__":
    sample_code = """
def complex_function(x):
    if x > 0:
        for i in range(x):
            if i % 2 == 0:
                print(i)
            else:
                print("Tek")
    else:
        print("Negatif")
    """
    metrics = QualityMetrics(sample_code)
    print(metrics.calculate_complexity())