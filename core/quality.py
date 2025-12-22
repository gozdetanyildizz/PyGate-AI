import ast
import os
import difflib

class QualityEngine:
    def __init__(self):
        pass

    def detect_code_smells(self, content):
        """Fonksiyon uzunluğu ve parametre sayısı gibi kod kokularını yakalar."""
        smells = []
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    # Smell 1: Çok fazla parametre (Sınır: 5)
                    if len(node.args.args) > 5:
                        smells.append({
                            "Tip": "Gereksiz Parametre", 
                            "Detay": f"'{node.name}' fonksiyonu {len(node.args.args)} parametre alıyor.", 
                            "Satır": node.lineno
                        })
                    
                    # Smell 2: Çok uzun fonksiyon (Sınır: 50 satır)
                    length = getattr(node, 'end_lineno', node.lineno + 50) - node.lineno
                    if length > 50:
                        smells.append({
                            "Tip": "Uzun Metot", 
                            "Detay": f"'{node.name}' fonksiyonu çok uzun ({length} satır).", 
                            "Satır": node.lineno
                        })
        except Exception:
            pass
        return smells

    def detect_duplication(self, file_map, min_lines=4):
        """
        Gelişmiş Kopya Yakalama: Hem dosyalar arası hem dosya içi kopyaları bulur.
        Kopyanın boyutuna göre Önem Derecesi atar.
        """
        duplicates = []
        file_names = list(file_map.keys())
        
        for i in range(len(file_names)):
            for j in range(i, len(file_names)): 
                f1_name = file_names[i]
                f2_name = file_names[j]
                
                try:
                    content1 = file_map[f1_name].getvalue().decode("utf-8").splitlines()
                    content2 = file_map[f2_name].getvalue().decode("utf-8").splitlines()
                    
                    if len(content1) < min_lines or len(content2) < min_lines:
                        continue

                    sm = difflib.SequenceMatcher(None, content1, content2)
                    for block in sm.get_matching_blocks():
                        if i == j and block.a == block.b:
                            continue
                            
                        if block.size >= min_lines:
                            # Önem derecesini belirle
                            if block.size >= 10:
                                risk_label = "🔴 Yüksek"
                            elif block.size >= 6:
                                risk_label = "🟡 Orta"
                            else:
                                risk_label = "🔵 Düşük"

                            sample = content1[block.a].strip()
                            if len(sample) < 5: continue 

                            duplicates.append({
                                "Önem Derecesi": risk_label,
                                "Dosya A": f1_name, 
                                "Dosya B": f2_name, 
                                "Konum": f"A:S{block.a+1} ↔ B:S{block.b+1}",
                                "Boyut": f"{block.size} Satır",
                                "İçerik": f"{sample[:40]}..."
                            })
                except Exception:
                    continue
                    
        return duplicates

    def build_dependency_graph(self, file_map):
        """Dosyalar arasındaki import ilişkilerini haritalandırır."""
        edges = []
        project_modules = {os.path.splitext(f)[0] for f in file_map.keys()}

        for fname, file_obj in file_map.items():
            if not fname.endswith(".py"): continue
            try:
                content = file_obj.getvalue().decode("utf-8")
                tree = ast.parse(content)
                current_file_base = os.path.splitext(fname)[0]

                for node in ast.walk(tree):
                    target_module = None
                    if isinstance(node, ast.Import):
                        for n in node.names: target_module = n.name.split('.')[0]
                    elif isinstance(node, ast.ImportFrom) and node.module:
                        target_module = node.module.split('.')[0]

                    if target_module and target_module in project_modules:
                        if target_module != current_file_base:
                            edge = {"Kaynak": fname, "Hedef": target_module + ".py"}
                            if edge not in edges: edges.append(edge)
            except Exception: continue
        return edges