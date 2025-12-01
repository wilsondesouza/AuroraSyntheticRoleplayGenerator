import os
import json
import glob
import random

# Caminhos 
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TRADITIONAL_DIR = os.path.join(BASE_DIR, "output", "openrouter") 
AGENTIC_DIR = os.path.join(BASE_DIR, "output", "agentic_gold") 

OUTPUT_FILES = {
    "traditional": "dataset_traditional.jsonl",
    "agentic": "dataset_agentic.jsonl",
    "mixed": "dataset_mixed.jsonl"
}

def validate_conversation(convs):
    if not isinstance(convs, list):
        return False
    if len(convs) == 0:
        return False
        
    for msg in convs:
        if not isinstance(msg, dict):
            return False
        if "from" not in msg or "value" not in msg:
            return False
        if not isinstance(msg["from"], str) or not isinstance(msg["value"], str):
            # Tenta converter para string se for número
            try:
                msg["from"] = str(msg["from"])
                msg["value"] = str(msg["value"])
            except:
                return False
    return True

def load_json_files(directory, tag):
    data = []
    files = glob.glob(os.path.join(directory, "*.json"))
    
    print(f"Lendo {len(files)} arquivos de {tag}...")
    
    for file_path in files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = json.load(f)
                
                # Verifica se é formato ShareGPT válido E valida profundamente
                if "conversations" in content and validate_conversation(content["conversations"]):
                    clean_entry = {
                        "conversations": content["conversations"],
                        "source": tag
                    }
                    data.append(clean_entry)
                else:
                    print(f"  [Ignorado] Arquivo inválido ou corrompido: {os.path.basename(file_path)}")
                    
        except Exception as e:
            print(f"Erro ao ler {file_path}: {e}")
            
    return data

def save_jsonl(data, filename):
    print(f"Salvando {len(data)} diálogos em {filename}...")
    with open(filename, 'w', encoding='utf-8') as f:
        for entry in data:
            json.dump(entry, f, ensure_ascii=False)
            f.write('\n')

def main():
    # 1. Carregar dados
    traditional_data = load_json_files(TRADITIONAL_DIR, "traditional")
    agentic_data = load_json_files(AGENTIC_DIR, "agentic")
    
    # 2. Salvar versões isoladas
    save_jsonl(traditional_data, OUTPUT_FILES["traditional"])
    save_jsonl(agentic_data, OUTPUT_FILES["agentic"])
    
    # 3. Criar versão mista
    mixed_data = traditional_data + agentic_data
    random.shuffle(mixed_data)
    save_jsonl(mixed_data, OUTPUT_FILES["mixed"])
    
    print("\nConcluído! Arquivos gerados:")
    print(f"1. {OUTPUT_FILES['traditional']} ({len(traditional_data)} diálogos)")
    print(f"2. {OUTPUT_FILES['agentic']} ({len(agentic_data)} diálogos)")
    print(f"3. {OUTPUT_FILES['mixed']} ({len(mixed_data)} diálogos)")

if __name__ == "__main__":
    main()
