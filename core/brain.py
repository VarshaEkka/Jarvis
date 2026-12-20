
import os
import json
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai

ROOT = Path(__file__).resolve().parent.parent

load_dotenv(ROOT / ".env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found.")

client = genai.Client(api_key=api_key)

MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite"
]

MEMORY_FILE = ROOT / "memory" / "conversation.json"
MEMORY_FILE.parent.mkdir(exist_ok=True)


def load_memory():
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_memory(history):
    # Keep only the latest 20 messages
    history = history[-20:]

    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4, ensure_ascii=False)


def ask_ai(question):

    history = load_memory()

    contents = [
        {
            "role": item["role"],
            "parts": [{"text": item["text"]}]
        }
        for item in history
    ]

    contents.append({
        "role": "user",
        "parts": [{"text": question}]
    })

    for model in MODELS:
        for attempt in range(2):
            try:
                print("JARVIS AI MODEL:", model)

                response = client.models.generate_content(
                    model=model,
                    contents=contents,
                    config={
                        "system_instruction": (
                            "You are JARVIS, a sophisticated personal AI "
                            "assistant inspired by a futuristic butler. "
                            "Be helpful, intelligent, "
                            "natural and concise."
                        )
                    }
                )

                answer = response.text

                if not answer:
                    return "I couldn't generate a response."

                history.append({
                    "role": "user",
                    "text": question
                })

                history.append({
                    "role": "model",
                    "text": answer
                })

                save_memory(history)

                return answer.strip()

            except Exception as error:
                print("AI ERROR:", error)

                if attempt == 0:
                    time.sleep(5)

    return "My AI systems are temporarily unavailable."
