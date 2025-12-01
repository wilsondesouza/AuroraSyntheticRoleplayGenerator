# Aurora Synthetic Roleplay Generator (PT-BR) 🇧🇷

Este repositório contém um conjunto de ferramentas para geração de dados sintéticos de alta qualidade focados em **Roleplay** e **Escrita Criativa** em Português do Brasil.

O objetivo é criar datasets de **roleplay** para Fine-Tuning de LLMs (Large Language Models), especializando o modelo em **escrita criativa** e **roleplay**, focando em naturalidade do idioma, gírias, coerência emocional e diversidade de cenários.

## Dataset
Confira o dataset no meu repositório na **[HuggingFace](https://huggingface.co/datasets/juni0rs0uza/aurora-dataset-roleplay-ptbr)**

---

## 📂 Estrutura do Projeto

O projeto utiliza três abordagens distintas de geração:

### 1. Agentic Workflow 🎭
**Script:** `agentic_generate_dialogues.py`

**Prompt:** Dentro do script

A abordagem mais avançada. Simula um ambiente onde múltiplos agentes de IA interagem sem saber o "roteiro" um do outro.
- **The Creator:** Gera um cenário, personas e o conflito inicial.
- **Agent A & Agent B:** IAs independentes que assumem os papéis. Elas não "escrevem uma história", elas *vivem* o personagem turno a turno.
- **Vantagem:** Gera reações genuínas, interrupções, mal-entendidos e uma dinâmica muito mais humana e imprevisível.
- **Output:** Pasta `output/agentic_gold`.

### 2. Traditional Pipeline 📝
**Script:** `generate_dialogues.py`

**Prompt:** `prompts.py`

A abordagem clássica sequencial.
- **Fluxo:** Creator (Cria a ideia) -> Writer (Escreve o diálogo inteiro) -> Reviewer (Melhora o estilo) -> Normalizer (Formata para JSON).
- **Vantagem:** Maior controle sobre a estrutura e tamanho do texto. Ótimo para volume.
- **Desvantagem:** Pode sofrer de "mesmice" estrutural se não for bem calibrado.
- **Output:** Pasta `output/traditional`.

### 3. Local Generation (Experimental) 🧪
**Script:** `local_generate_dialogues.py`

**Prompt:** `local_prompts.py`

Ferramentas desenhadas para rodar inteiramente offline usando `llama-cpp-python` e modelos GGUF locais.
- **Vantagem:** Privacidade total e custo zero.
- **Desvantagem:** Requer hardware robusto (GPU com boa VRAM) para manter coerência em contextos longos.

---

## 🚀 Como Usar (API)

### Pré-requisitos
```bash
python -m venv .venv
.venv/scripts/activate
pip install requests python-dotenv
```

### Configuração
Crie um arquivo `.env` na raiz com sua chave:
```env
OPENROUTER_API_KEY=sua-key-aqui
```

### Executando
Para gerar o dataset Agêntico (loop infinito até interrupção):
```bash
python generation/agentic_generate_dialogues.py
```
Para gerar o dataset Tradicional (loop com mil iterações):
```bash
python generation/generate_dialogues.py
```

---

## 🚀 Como Usar (Local)

### Pré-requisitos
```bash
python3.10 -m venv .venv
.venv/scripts/activate
pip install pip install llama-cpp-python --prefer-binary --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cu124
pip install tqdm
```

### Executando
Para gerar o dataset Tradicional (loop com mil iterações):
```bash
python generation/generate_dialogues.py
```
Fica a ideia para utilizar o modo Agentic Workflow na geração local 😉

---

## 📊 Formato dos Dados
Todos os scripts exportam no formato **ShareGPT**, padrão da indústria para Fine-Tuning:

```json
{
  "conversations": [
    {
      "from": "system",
      "value": "Contexto e Personas..."
    },
    {
      "from": "human",
      "value": "Fala do usuário/personagem A"
    },
    {
      "from": "gpt",
      "value": "Resposta do personagem B"
    }
  ]
}
```

### 🧹 Limpeza e Tratamento
Algumas saídas da geração tradicional, mesmo com prompts explicítos, acabam , vez ou outra, sendo geradas com poucos turnos ou com estrutura inválida para o formato **ShareGPT**
Para não usar esses arquivos e correr o risco de viciar o modelo (quebrar padrão de estrutura ou respostas curtas) execute o `clean_dataset.py` para realizar a limpeza desses arquivos.

### ✔️ Validação
Por fim, antes de usar os dados para o refino do modelo, execute o `prepare_dataset.py` para fazer uma validação profunda e completa do formato dos arquivos após sua unificação.

---

## 📝 Licença
MIT

---

<details><summary style="font-size: 1.5rem; font-weight: 600;">Disclaimer</summary>Ao iniciar a geração via API, foram feitos inúmeros testes com longos momentos de espera para não sobrecarregar a API. Conforme foi-se verificando que a API estava suportando, os tempos de espera foram sendo reduzidos. Houve preocupação real em não sobrecarregar a API e assim não atrapalhar demais utilizadores.</details>