import os
import json
import requests
import re
from modules.prompts import (
    STRUCTURED_EXTRACTION_PROMPT,
    QA_PROMPT
)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3.5:latest") # Using Qwen via Ollama

def ask_ollama(prompt, format_json=False):
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": True,
        "options": {
            "num_predict": 4096,
            "num_ctx": 8192
        }
    }
    if format_json:
        payload["format"] = "json"
        
    try:
        print(f"\n[DEBUG] Sending request to Ollama ({OLLAMA_URL}) for model {OLLAMA_MODEL}...")
        
        # Use a large read timeout (600s) because parsing a long PDF prompt takes time before the first stream chunk
        response = requests.post(OLLAMA_URL, json=payload, stream=True, timeout=(10, 600))
        response.raise_for_status()
        
        full_response = ""
        for line in response.iter_lines():
            if line:
                chunk = json.loads(line)
                
                # Some models might use the response field, others might have a thinking field in streams
                if "response" in chunk:
                    full_response += chunk["response"]
                if "thinking" in chunk:
                    # In some Ollama versions, thinking is streamed separately
                    pass 
                    
                if chunk.get("done"):
                    print(f"[DEBUG] Ollama Generation Complete. Reason: {chunk.get('done_reason')}")
                    break
                    
        return full_response
    except Exception as e:
        print(f"[DEBUG] Ollama Request Failed: {e}")
        return f'{{"error": "Ollama Error: {str(e)}" }}' if format_json else f"Ollama Error: {str(e)}"


def analyze_paper(paper_text):
    prompt = STRUCTURED_EXTRACTION_PROMPT.replace("{paper}", paper_text)
    
    # Qwen3.5 sometimes returns an empty string when forced with format="json" in Ollama
    result_text = ask_ollama(prompt, format_json=False)
    
    try:
        clean_text = result_text.strip()
        
        # 1. Try to find markdown block
        match = re.search(r'```(?:json)?\s*(.*?)\s*```', clean_text, re.DOTALL)
        if match:
            clean_text = match.group(1)
            
        # 2. Try to find first { and last } if it still fails or has conversational prefix
        start = clean_text.find('{')
        end = clean_text.rfind('}')
        if start != -1 and end != -1 and end > start:
            clean_text = clean_text[start:end+1]
                
        parsed = json.loads(clean_text)
        return parsed
    except Exception as e:
        print(f"FAILED TO PARSE. RAW RESPONSE: {result_text}")
        return {"error": f"Failed to parse structured JSON from model: {str(e)}", "raw": result_text}


def answer_question(paper_text, question):
    prompt = QA_PROMPT.replace("{paper}", paper_text).replace("{question}", question)
    return ask_ollama(prompt)
