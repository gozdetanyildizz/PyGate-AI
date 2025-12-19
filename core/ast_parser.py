import ast

class CodeParser:
    def __init__(self, file_path):
        self.file_path = file_path
        self.tree = None
        self.metadata = {
            "functions": [],
            "classes": [],
            "total_lines": 0
        }

    def parse(self):
        """Dosyayı okur ve AST ağacına dönüştürür."""
        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                content = file.read()
                self.tree = ast.parse(content)
                self.metadata["total_lines"] = len(content.splitlines())
            return True
        except Exception as e:
            print(f"Hata: Dosya okunurken bir problem oluştu: {e}")
            return False

    def extract_info(self):
        """AST ağacını gezerek fonksiyon ve sınıf bilgilerini toplar."""
        if not self.tree:
            return

        for node in ast.walk(self.tree):
            # Fonksiyonları yakala
            if isinstance(node, ast.FunctionDef):
                func_info = {
                    "name": node.name,
                    "line_no": node.lineno,
                    "args": [arg.arg for arg in node.args.args],
                    "type": "Method" if self._is_inside_class(node) else "Function"
                }
                self.metadata["functions"].append(func_info)

            # Sınıfları yakala
            elif isinstance(node, ast.ClassDef):
                class_info = {
                    "name": node.name,
                    "line_no": node.lineno,
                    "methods_count": len([n for n in node.body if isinstance(n, ast.FunctionDef)])
                }
                self.metadata["classes"].append(class_info)

        return self.metadata

    def _is_inside_class(self, node):
        """Fonksiyonun bir sınıf içinde olup olmadığını kontrol eder."""
        # Basitlik için bu aşamada üst düğümlere bakılabilir
        for parent in ast.walk(self.tree):
            if isinstance(parent, ast.ClassDef):
                if node in parent.body:
                    return True
        return False

# Test amaçlı kullanım
if __name__ == "__main__":
    parser = CodeParser("core/ast_parser.py") # Kendi kendini analiz etsin
    if parser.parse():
        results = parser.extract_info()
        print(f"Analiz Tamamlandı: {results}")