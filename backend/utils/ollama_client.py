# backend/utils/ollama_client.py

import subprocess

def call_ollama(model: str, prompt: str) -> str:
    """
    Calls the local Ollama model (e.g., llama3:8b) with a given prompt.
    Compatible with Ollama v0.6.x (no --json flag).
    Returns plain text output.
    """
    try:
        # ✅ Use old-style command (no --json)
        cmd = ["ollama", "run", model]
        print(f"[Ollama] Running: {' '.join(cmd)}")

        # Run the model and send the prompt
        process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",   # ✅ Force UTF-8 decoding
            errors="replace"    # ✅ Replace invalid chars instead of crashing
        )

        stdout, stderr = process.communicate(prompt)

        if stderr:
            print("[Ollama STDERR]:", stderr)

        # Just return the plain text output
        return stdout.strip()

    except Exception as e:
        print(f"❌ Error calling Ollama: {e}")
        return ""
