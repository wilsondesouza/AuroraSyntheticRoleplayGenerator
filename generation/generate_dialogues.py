import os
import json
import time
import random
import requests
from dotenv import load_dotenv
from prompts.prompts import PROMPT_CREATOR, PROMPT_GENERATOR, PROMPT_NORMALIZER, PROMPT_REVIEWER

# Carregar variáveis de ambiente
load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
SITE_URL = "https://github.com/wilsondesouza/Fine-Tuning"
APP_NAME = "SyntheticRoleplayGenerator"

# Listas de Modelos Free (SOTA) na OpenRouter
# Prioridade: 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 7
MODELS = {
    "creator": [
        #"google/gemini-2.0-flash-exp:free",
        #"nousresearch/hermes-3-llama-3.1-405b:free",
        #"meta-llama/llama-3.3-70b-instruct:free",
        #"qwen/qwen3-235b-a22b:free",
        "x-ai/grok-4.1-fast:free",
        #"alibaba/tongyi-deepresearch-30b-a3b:free",
        #"tngtech/deepseek-r1t-chimera:free"
    ],
    "generator": [
        #"nousresearch/hermes-3-llama-3.1-405b:free",
        #"meta-llama/llama-3.3-70b-instruct:free",
        "x-ai/grok-4.1-fast:free",
        #"cognitivecomputations/dolphin-mistral-24b-venice-edition:free",
        #"google/gemma-3-27b-it:free",
        #"mistralai/mistral-small-3.1-24b-instruct:free",
        #"tngtech/tng-r1t-chimera:free",
        #"google/gemma-3-12b-it:free",
        
    ],
    "normalizer": [
        #"google/gemini-2.0-flash-exp:free",
        #"meta-llama/llama-3.3-70b-instruct:free",
        #"mistralai/mistral-small-3.1-24b-instruct:free",
        #"qwen/qwen3-coder:free",
        "x-ai/grok-4.1-fast:free",
        #"kwaipilot/kat-coder-pro:free",
        #"nvidia/nemotron-nano-12b-v2-vl:free",
        #"tngtech/deepseek-r1t2-chimera:free",
        
    ],
    "reviewer": [
        "x-ai/grok-4.1-fast:free",
        #"google/gemini-2.0-flash-exp:free",
        #"meta-llama/llama-3.3-70b-instruct:free",
        #"z-ai/glm-4.5-air:free",
        #"qwen/qwen3-235b-a22b:free",
        #"moonshotai/kimi-k2:free",
        #"meituan/longcat-flash-chat:free",
        #"openai/gpt-oss-20b:free",       
    ]
}

def call_openrouter(messages, model_list, temperature=0.7):
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "HTTP-Referer": SITE_URL,
        "X-Title": APP_NAME,
        "Content-Type": "application/json"
    }

    for model in model_list:
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "response_format": {"type": "json_object"} # Forçar JSON
        }
        
        try:
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=150 # Timeout generoso para geração longa
            )
            
            if response.status_code == 200:
                data = response.json()
                if "choices" in data and len(data["choices"]) > 0:
                    content = data["choices"][0]["message"]["content"]
                    return content
                else:
                    print(f"     Erro: Resposta vazia do modelo {model}")
            elif response.status_code == 429:
                print(f"     Rate Limit (429) no modelo {model}. Tentando próximo...")
                time.sleep(1.5) # Espera curta antes do próximo
            else:
                print(f"     Erro {response.status_code}: {response.text}")
                
        except Exception as e:
            print(f"     Exceção ao chamar {model}: {e}")
            
    raise Exception("Todos os modelos falharam.")

def clean_json_string(text):
    """Remove markdown code blocks se existirem"""
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    if text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()

def run_pipeline(iteration_id):
    print(f"\n=== Iniciando Iteração {iteration_id} ===")
    
    # 1. Criador de Mundos
    print("[1/4] Criando Mundo...")
    try:
        world_json_str = call_openrouter(
            [{"role": "system", "content": PROMPT_CREATOR}, 
             {"role": "user", "content": "Gere uma nova semente de roleplay criativa."}],
            MODELS["creator"],
            temperature=0.9 # Alta criatividade
        )
        world_data = json.loads(clean_json_string(world_json_str))
        print(f"      Cenário: {world_data.get('setting', {}).get('context', 'N/A')[:50]}...")
    except Exception as e:
        print(f"Falha no passo 1: {e}")
        return None

    # 2. Gerador Sintético
    print("[2/4] Escrevendo Diálogo...")
    try:
        dialogue_json_str = call_openrouter(
            [{"role": "system", "content": PROMPT_GENERATOR}, 
             {"role": "user", "content": json.dumps(world_data, ensure_ascii=False)}],
            MODELS["generator"],
            temperature=0.7
        )
        dialogue_data = json.loads(clean_json_string(dialogue_json_str))
        print(f"      Turnos gerados: {len(dialogue_data.get('conversations', []))}")
    except Exception as e:
        print(f"Falha no passo 2: {e}")
        return None

    # 3. Normalizador
    print("[3/4] Normalizando...")
    try:
        normalized_json_str = call_openrouter(
            [{"role": "system", "content": PROMPT_NORMALIZER}, 
             {"role": "user", "content": json.dumps(dialogue_data, ensure_ascii=False)}],
            MODELS["normalizer"],
            temperature=0.1 # Baixa temperatura para lógica
        )
        normalized_data = json.loads(clean_json_string(normalized_json_str))
    except Exception as e:
        print(f"Falha no passo 3: {e}")
        return None

    # 4. Revisor Final
    print("[4/4] Revisando e Humanizando...")
    try:
        final_json_str = call_openrouter(
            [{"role": "system", "content": PROMPT_REVIEWER}, 
             {"role": "user", "content": json.dumps(normalized_data, ensure_ascii=False)}],
            MODELS["reviewer"],
            temperature=0.6
        )
        final_data = json.loads(clean_json_string(final_json_str))
    except Exception as e:
        print(f"Falha no passo 4: {e}")
        return None

    return final_data

# Configuração de Execução
NUM_DIALOGUES = 1000

def main():
    # Cria pasta específica para saídas da API
    output_dir = "output/traditional"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    print(f"Iniciando geração de {NUM_DIALOGUES} diálogos sintéticos...")
    print(f"Salvando arquivos individuais em: {output_dir}")
    
    success_count = 0
    
    for i in range(NUM_DIALOGUES):
        result = run_pipeline(i+1)
        
        if result:
            # Salva um arquivo JSON individual por diálogo
            timestamp = int(time.time())
            filename = f"dialogue_{timestamp}_{i+1}.json"
            file_path = os.path.join(output_dir, filename)
            
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
                
            success_count += 1
            print(f"      -> Sucesso! Salvo em: {filename}")
        else:
            print("      -> Falha na iteração.")
            
        # Pausa para respeitar rate limits
        print("Aguardando 5s para aliviar API...")
        time.sleep(5)

    print(f"\nConcluído! {success_count}/{NUM_DIALOGUES} gerados com sucesso.")

if __name__ == "__main__":
    if not OPENROUTER_API_KEY:
        print("ERRO: OPENROUTER_API_KEY não encontrada no arquivo .env ou variáveis de ambiente.")
    else:
        main()
