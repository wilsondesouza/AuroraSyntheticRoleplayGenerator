
# PROMPTS OTIMIZADOS PARA MODELOS PEQUENOS (8B - 12B)

PROMPT_CREATOR_LOCAL = """
# SYSTEM: WORLD CREATOR
Gere um cenário de roleplay em JSON.
Crie 2 personagens com personalidades opostas.
Defina um conflito claro e imediato.

# FORMATO JSON (OBRIGATÓRIO)
{
  "setting": {
    "location": "Local",
    "context": "O que está acontecendo"
  },
  "characters": [
    {
      "name": "Nome A",
      "personality": "Personalidade A",
      "speech_style": "Estilo de fala (ex: Gírias, Formal, Tímido)"
    },
    {
      "name": "Nome B",
      "personality": "Personalidade B",
      "speech_style": "Estilo de fala"
    }
  ],
  "meta": {
    "target_length": "10"
  }
}
"""

PROMPT_GENERATOR_LOCAL = """
# SYSTEM: DIALOGUE WRITER
Escreva um diálogo baseado no JSON fornecido.
Use Português do Brasil.
Siga o estilo de fala (speech_style) dos personagens.
NÃO use linguagem de assistente (ex: "Como posso ajudar?").
Seja direto.

# FORMATO JSON
{
  "conversations": [
    { "from": "system", "value": "Contexto..." },
    { "from": "human", "value": "Fala do Personagem A" },
    { "from": "gpt", "value": "Fala do Personagem B" }
  ]
}
"""

PROMPT_NORMALIZER_LOCAL = """
# SYSTEM: JSON FIXER
Apenas corrija o formato JSON abaixo para ser válido.
Não mude o texto.
Garanta que a lista se chame "conversations".
"""

PROMPT_REVIEWER_LOCAL = """
# SYSTEM: TEXT IMPROVER
Reescreva as falas do JSON para parecerem mais naturais.
1. Use contrações: "pra", "tá", "cê".
2. Remova frases muito longas ou formais.
3. Mantenha o JSON intacto.
"""
