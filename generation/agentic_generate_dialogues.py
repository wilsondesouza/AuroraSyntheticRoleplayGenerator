import os
import json
import time
import random
import requests
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
SITE_URL = "https://github.com/wilsondesouza/Fine-Tuning"
APP_NAME = "AgenticRoleplay"

# --- CONFIGURAÇÃO ---
OUTPUT_DIR = "output/agentic_gold"
TURNS_PER_DIALOGUE = 16 # (A -> B -> A -> B...)

# Modelos Rápidos e Inteligentes para Chat em Tempo Real
MODELS = {
    "creator": ["x-ai/grok-4.1-fast:free"],
    "agent_a": ["x-ai/grok-4.1-fast:free"],
    "agent_b": ["x-ai/grok-4.1-fast:free"]
}

# Lista de Gêneros para garantir variedade
GENRES = [
    "Medieval Fantasy (Knights, Magic, Kingdoms)",
    "Cyberpunk / Dystopian (High Tech, Low Life, Corporations)",
    "Modern Crime / Noir (Detectives, Mafia, Heists)",
    "Western (Cowboys, Outlaws, Frontier)",
    "Post-Apocalyptic (Survival, Zombies, Ruins)",
    "Victorian Mystery / Steampunk (Gaslight, Gears, Occult)",
    "Contemporary Drama (Workplace, Family, Relationships)",
    "Historical Fiction (Ancient Rome, Vikings, Samurai, WWII)",
    "Sci-Fi (Space Exploration, AI, Aliens) - Avoid generic tropes",
    "Supernatural / Urban Fantasy (Vampires, Werewolves in modern cities)"
]

# --- PROMPTS ---
PROMPT_CREATOR = """
Gere um cenário de interação interessante entre dois personagens.
Gênero Obrigatório: {genre}

IMPORTANTE:
- Evite clichês excessivos.
- Evite repetir sobrenomes comuns como 'Voss', 'Ren', 'Hale'. Seja criativo com nomes.
- Apenas 20% dos cenários devem ter teor romântico/erótico.
- Evite pornografia explícita gratuita. Se houver romance, foque na tensão emocional, sensualidade e sentimentos.
- Crie personagens com motivações complexas (resolver um mistério, sobreviver a uma ameaça, debater uma ideia, etc).

Retorne APENAS um JSON:
{{
  "context": "Descrição detalhada da situação e do ambiente.",
  "char_a": {{"name": "Nome", "persona": "Personalidade, motivações e medos", "style": "Estilo de fala (formal, gírias, poético, etc)"}},
  "char_b": {{"name": "Nome", "persona": "Personalidade, motivações e medos", "style": "Estilo de fala"}},
  "starter": "A primeira fala ou ação que inicia a interação (feita pelo Char A)"
}}
"""

PROMPT_AGENT = """
Você é {name}.
Sua personalidade: {persona}
Seu estilo de fala: {style}
Contexto atual: {context}

INSTRUÇÕES DE ROLEPLAY:
1. Responda à última fala do outro personagem de forma autêntica e fiel à sua persona.
2. Mantenha a coerência com o tom do cenário. Se não for um cenário erótico, NÃO o transforme em um.
3. Use linguagem natural e humana. Gírias e palavrões são permitidos se fizerem sentido para o personagem.
4. Se a cena envolver romance ou intimidade, foque na química, nas emoções e nas sensações físicas de forma sensual, mas evite descrições mecânicas excessivamente explícitas ou vulgares, a menos que estritamente necessário para a trama.
5. Mantenha o foco no objetivo do seu personagem na cena (fugir, descobrir a verdade, convencer o outro, etc).
6. Retorne APENAS a sua fala/ação.
"""

def call_api(messages, model_list, temp=0.8, max_tokens=500):
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "HTTP-Referer": SITE_URL,
        "X-Title": APP_NAME,
        "Content-Type": "application/json"
    }
    
    for model in model_list:
        try:
            payload = {
                "model": model,
                "messages": messages,
                "temperature": temp,
                "max_tokens": max_tokens
            }
            response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload, timeout=60)
            
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
            elif response.status_code == 429:
                print(f"  [429] Rate Limit no {model}. Trocando...")
                time.sleep(1.5)
        except Exception as e:
            print(f"  [Erro] {model}: {e}")
            
    return None

def clean_json(text):
    text = text.strip()
    if text.startswith("```json"): text = text[7:]
    if text.endswith("```"): text = text[:-3]
    return text.strip()

def run_agentic_session(session_id):
    print(f"\n=== Sessão Agêntica {session_id} ===")
    
    # 1. Criar o Cenário
    selected_genre = random.choice(GENRES)
    print(f"1. Criando Cenário ({selected_genre})...")
    
    formatted_prompt = PROMPT_CREATOR.format(genre=selected_genre)
    # max_tokens=1500 para o criador garantir detalhes suficientes
    raw_scenario = call_api([{"role": "user", "content": formatted_prompt}], MODELS["creator"], max_tokens=1500)
    if not raw_scenario: return None
    
    try:
        # Limpar blocos de código markdown antes de decodificar
        cleaned_scenario = clean_json(raw_scenario)
        scenario = json.loads(cleaned_scenario)
    except json.JSONDecodeError as e:
        print(f"  Falha ao decodificar cenário. Erro: {e}")
        print(f"  Conteúdo recebido: {raw_scenario[:200]}...") # Debug
        return None

    print(f"  Cenário: {scenario['char_a']['name']} vs {scenario['char_b']['name']}")
    
    # Histórico do Chat (ShareGPT Format)
    history = [
        {"from": "system", "value": f"Contexto: {scenario['context']}\nPersonagens: {scenario['char_a']['name']} vs {scenario['char_b']['name']}"},
        {"from": "human", "value": scenario['starter']} # Char A começa
    ]
    
    # Loop de Conversa
    # Inicia com Char B respondendo
    current_speaker = "char_b" 
    
    for turn in range(TURNS_PER_DIALOGUE):
        
        # Define quem fala e quem ouve
        if current_speaker == "char_b":
            agent_data = scenario['char_b']
            model_list = MODELS["agent_b"]
            last_msg = history[-1]['value']
            role_label = "gpt"
        else:
            agent_data = scenario['char_a']
            model_list = MODELS["agent_a"]
            last_msg = history[-1]['value']
            role_label = "human"
            
        # Monta o prompt do agente
        agent_prompt = PROMPT_AGENT.format(
            name=agent_data['name'],
            persona=agent_data['persona'],
            style=agent_data['style'],
            context=scenario['context']
        )
        
        # O agente vê o histórico recente para manter coerência
        messages = [
            {"role": "system", "content": agent_prompt},
            {"role": "user", "content": f"Última fala de {scenario['char_a' if current_speaker == 'char_b' else 'char_b']['name']}: \"{last_msg}\""}
        ]
        
        response = call_api(messages, model_list)
        if not response: break
        
        # Adiciona ao histórico
        history.append({"from": role_label, "value": response})
        
        # Troca o turno
        current_speaker = "char_a" if current_speaker == "char_b" else "char_b"
        
        # Pausa de segurança para API
        time.sleep(1.5) 

    return {"conversations": history}

def main():
    if not os.path.exists(OUTPUT_DIR): os.makedirs(OUTPUT_DIR)
    
    print(f"Iniciando Pipeline Agêntico (Gold Dataset)")
    print(f"Saída: {OUTPUT_DIR}")
    print(f"Modo Infinito: Pressione Ctrl+C para parar.")
    
    i = 1
    while True:
        try:
            result = run_agentic_session(i)
            if result:
                filename = f"agentic_dialogue_{int(time.time())}_{i}.json"
                with open(os.path.join(OUTPUT_DIR, filename), "w", encoding="utf-8") as f:
                    json.dump(result, f, ensure_ascii=False, indent=2)
                print(f"  [Salvo] {filename}")
            
            print("  Resfriando API (5s)...")
            time.sleep(5)
            i += 1
        except KeyboardInterrupt:
            print("\nInterrompido pelo usuário.")
            break
        except Exception as e:
            print(f"\nErro inesperado: {e}")
            print("Tentando continuar em 5s...")
            time.sleep(5)

if __name__ == "__main__":
    main()
