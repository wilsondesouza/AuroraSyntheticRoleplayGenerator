import os
import json
import time
import random
import logging
from typing import Dict, List, Optional
from tqdm import tqdm

# Verifica se llama-cpp-python está instalado
try:
    from llama_cpp import Llama
except ImportError:
    print("ERRO CRÍTICO: A biblioteca 'llama-cpp-python' não está instalada.")
    exit(1)

# Importa os prompts para geração local
try:
    from prompts.local_prompts import PROMPT_CREATOR_LOCAL, PROMPT_GENERATOR_LOCAL, PROMPT_NORMALIZER_LOCAL, PROMPT_REVIEWER_LOCAL
except ImportError:
    import sys
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from prompts.local_prompts import PROMPT_CREATOR_LOCAL, PROMPT_GENERATOR_LOCAL, PROMPT_NORMALIZER_LOCAL, PROMPT_REVIEWER_LOCAL

# --- CONFIGURAÇÃO ---
MODEL_PATH = "../../models/seu_modelo.gguf"  # Atualize para o caminho do seu modelo GGUF - Utilize caminho absoluto para evitar erros

# Lista de temas para garantir variedade
THEMES = [
    "Cyberpunk Noir", "Fantasia Medieval Sombria", "Slice of Life Moderno", "Sci-Fi Espacial", 
    "Terror Psicológico", "Drama Policial", "Comédia Romântica", "Pós-Apocalíptico", 
    "Mistério Sobrenatural", "Steampunk", "Western", "Thriller Corporativo",
    "Drama Familiar", "Aventura na Selva", "Investigação Jornalística"
]

# Configurações de Geração Local
CONFIG = {
    "n_ctx": 8192,          # Tamanho do contexto (ajuste conforme a VRAM)
    "n_gpu_layers": -1,     # -1 para todas as camadas possíveis da GPU
    "n_threads": 8,         # Threads de CPU para processamento
    "verbose": False,       # Reduz logs do llama.cpp
    "temperature": 0.7,     # Ajuda a evitar alucinação
    "top_p": 0.9,           
    "repeat_penalty": 1.1,  # Ajuda a evitar bloqueio criativo
}

OUTPUT_DIR = "output/local"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Configuração de Logs
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(OUTPUT_DIR, "generation.log")),
        logging.StreamHandler()
    ]
)

class LocalPipeline:
    def __init__(self, model_path: str):
        if not os.path.exists(model_path):
            logging.error(f"Modelo não encontrado em: {model_path}")
            logging.error("Por favor, baixe um modelo GGUF e atualize a variável MODEL_PATH no script.")
            raise FileNotFoundError(f"Modelo não encontrado: {model_path}")

        logging.info(f"Carregando modelo local: {os.path.basename(model_path)}...")
        self.llm = Llama(
            model_path=model_path,
            n_ctx=CONFIG["n_ctx"],
            n_gpu_layers=CONFIG["n_gpu_layers"],
            n_threads=CONFIG["n_threads"],
            verbose=CONFIG["verbose"],
            chat_format="chatml" # Geralmente seguro para modelos modernos (Hermes, Llama 3)
        )
        logging.info("Modelo carregado com sucesso!")

    def generate(self, system_prompt: str, user_content: str, json_mode: bool = True) -> Optional[str]:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]

        response_format = {"type": "json_object"} if json_mode else None

        try:
            output = self.llm.create_chat_completion(
                messages=messages,
                temperature=CONFIG["temperature"],
                top_p=CONFIG["top_p"],
                response_format=response_format,
                max_tokens=4096 # Limite de segurança para evitar loops infinitos
            )
            return output['choices'][0]['message']['content']
        except Exception as e:
            logging.error(f"Erro na geração local: {e}")
            return None

    def run_pipeline(self, iteration_id: int):
        logging.info(f"--- Iniciando Iteração {iteration_id} ---")

        # 1. CREATOR
        logging.info("1. Executando Creator...")
        
        # Injeta aleatoriedade no prompt para evitar repetição
        theme = random.choice(THEMES)
        random_seed = random.randint(1, 999999)
        creator_input = f"Gere um novo cenário de roleplay único. Tema: {theme}. Seed de variação: {random_seed}"
        
        seed_json = self.generate(PROMPT_CREATOR_LOCAL, creator_input, json_mode=True)
        if not seed_json: return

        # 2. GENERATOR
        logging.info("2. Executando Generator...")
        raw_dialogue = self.generate(PROMPT_GENERATOR_LOCAL, f"Input JSON: {seed_json}", json_mode=True)
        if not raw_dialogue: return

        # 3. NORMALIZER
        logging.info("3. Executando Normalizer...")
        normalized_dialogue = self.generate(PROMPT_NORMALIZER_LOCAL, f"Input JSON: {raw_dialogue}", json_mode=True)
        if not normalized_dialogue: return

        # 4. REVIEWER
        logging.info("4. Executando Reviewer...")
        final_dialogue = self.generate(PROMPT_REVIEWER_LOCAL, f"Input JSON: {normalized_dialogue}", json_mode=True)
        if not final_dialogue: return

        # Salvar resultado
        output_file = os.path.join(OUTPUT_DIR, f"dialogue_{iteration_id}.json")
        try:
            # Valida se é JSON válido antes de salvar
            data = json.loads(final_dialogue)
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logging.info(f"Sucesso! Salvo em: {output_file}")
        except json.JSONDecodeError:
            logging.error("Falha ao decodificar JSON final. Salvando texto bruto para debug.")
            with open(output_file.replace(".json", ".txt"), "w", encoding="utf-8") as f:
                f.write(final_dialogue)

def main():
    print("=== Pipeline de Geração Sintética Local (GGUF) ===")
    
    if "C:/Users/Wilson/..." in MODEL_PATH:
        print("AVISO: O caminho do modelo parece ser o padrão.")
        print(f"Verifique se o arquivo existe em: {MODEL_PATH}")
    
    try:
        pipeline = LocalPipeline(MODEL_PATH)
    except Exception as e:
        print(f"Falha na inicialização: {e}")
        return

    num_dialogues = 1000 # Defina quantos diálogos quer gerar por execução
    
    for i in tqdm(range(1, num_dialogues + 1), desc="Gerando Diálogos"):
        pipeline.run_pipeline(i)

if __name__ == "__main__":
    main()
