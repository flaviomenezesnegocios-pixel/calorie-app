from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import requests
import base64
import json
import os  # 🔥 NOVO

app = FastAPI()

# Libera frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🔐 ALTERAÇÃO CORRETA (SEGURA)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


@app.post("/analyze")
async def analyze_food(file: UploadFile = File(...)):
    contents = await file.read()
    base64_image = base64.b64encode(contents).decode("utf-8")

    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "gpt-4o-mini",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": """Analise essa imagem de comida e responda APENAS em JSON no seguinte formato:

{
  "foods": [
    {"name": "string", "calories": number}
  ],
  "total_calories": number,
  "analysis": "string",
  "suggestion": "string"
}

Regras:
- Não escreva nada fora do JSON
- Seja direto
- Calorias aproximadas
- Foco em emagrecimento"""
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}
                        }
                    ]
                }
            ]
        }
    )

    data = response.json()

    # 🔥 TRATAMENTO DE ERRO DA API
    if "error" in data:
        return {
            "error": "Erro na API",
            "details": data["error"]
        }

    # 🔥 GARANTE QUE 'choices' EXISTE
    if "choices" not in data:
        return {
            "error": "Resposta inesperada da API",
            "raw_response": data
        }

    content = data["choices"][0]["message"]["content"]

    # Limpa markdown
    clean_content = content.replace("```json", "").replace("```", "").strip()

    try:
        parsed = json.loads(clean_content)
        return parsed
    except:
        return {
            "error": "Erro ao interpretar JSON",
            "raw_response": content
        }