import os
import json

# Configuração
INPUT_DIR = "output/openrouter"
MIN_TURNS = 2 # Mínimo de turnos para considerar válido

def clean_dataset():
    print(f"=== Iniciando Limpeza em: {INPUT_DIR} ===")
    
    if not os.path.exists(INPUT_DIR):
        print(f"Diretório não encontrado: {INPUT_DIR}")
        return

    files = [f for f in os.listdir(INPUT_DIR) if f.endswith(".json")]
    print(f"Total de arquivos encontrados: {len(files)}")
    
    deleted_count = 0
    kept_count = 0
    
    for filename in files:
        filepath = os.path.join(INPUT_DIR, filename)
        
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            # Critérios de Validação
            is_valid = False
            reason = ""
            
            # 1. Verifica se tem a chave 'conversations'
            if "conversations" in data and isinstance(data["conversations"], list):
                # 2. Verifica o número de turnos
                if len(data["conversations"]) >= MIN_TURNS:
                    is_valid = True
                else:
                    reason = f"Poucos turnos ({len(data['conversations'])})"
            else:
                reason = "Estrutura inválida (sem 'conversations')"
            
            if not is_valid:
                print(f"[DELETADO] {filename} -> {reason}")
                f.close() # Garante fechamento antes de deletar
                os.remove(filepath)
                deleted_count += 1
            else:
                kept_count += 1
                
        except json.JSONDecodeError:
            print(f"[DELETADO] {filename} -> JSON Corrompido")
            os.remove(filepath)
            deleted_count += 1
        except Exception as e:
            print(f"[ERRO] {filename} -> {e}")

    print("\n=== Relatório Final ===")
    print(f"Arquivos Mantidos: {kept_count}")
    print(f"Arquivos Deletados: {deleted_count}")
    print(f"Taxa de Aproveitamento: {(kept_count / len(files) * 100):.1f}%")

if __name__ == "__main__":
    clean_dataset()
