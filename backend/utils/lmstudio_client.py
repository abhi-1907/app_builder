import requests

LMSTUDIO_API_URL = "http://localhost:1234/v1/chat/completions"

def call_lmstudio(model: str, prompt: str, system_prompt: str = None) -> str:
    """
    Calls LM Studio local API (OpenAI-compatible).
    Works with DeepSeek-Coder, Qwen, LLaMA, etc.
    """
    try:
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        messages.append({"role": "user", "content": prompt})

        response = requests.post(
            LMSTUDIO_API_URL,
            json={
                "model": model,
                "messages": messages,
                "temperature": 0.2,
            },
            timeout=120
        )

        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"].strip()

    except Exception as e:
        print(f"❌ Error calling LM Studio: {e}")
        return ""
