import os
import json
import logging
from typing import Dict, Any, Optional
from app.config import settings

logger = logging.getLogger("llm_service")

class LLMService:
    @staticmethod
    def get_active_provider_info() -> Dict[str, Any]:
        has_gemini = bool(settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY"))
        has_grok = bool(settings.GROK_API_KEY or os.getenv("GROK_API_KEY"))
        has_openai = bool(settings.OPENAI_API_KEY or os.getenv("OPENAI_API_KEY"))

        active_provider = settings.AI_PROVIDER.lower()
        if active_provider in ["grok", "groq"] and not has_grok:
            if has_gemini:
                active_provider = "gemini"
            elif has_openai:
                active_provider = "openai"
            else:
                active_provider = "heuristic"
        elif active_provider == "gemini" and not has_gemini:
            if has_grok:
                active_provider = "grok"
            elif has_openai:
                active_provider = "openai"
            else:
                active_provider = "heuristic"

        return {
            "active_provider": active_provider,
            "has_api_key": has_gemini or has_grok or has_openai,
            "providers": {
                "gemini": has_gemini,
                "grok": has_grok,
                "openai": has_openai,
                "heuristic": True
            }
        }

    @staticmethod
    def generate_completion(prompt: str, system_instruction: str = "") -> Optional[str]:
        info = LLMService.get_active_provider_info()
        provider = info["active_provider"]

        # Explicit heuristic mode — skip all external API calls
        if provider == "heuristic":
            return None

        # 1. Grok / Groq / OpenAI Provider
        grok_key = settings.GROK_API_KEY or os.getenv("GROK_API_KEY")
        openai_key = settings.OPENAI_API_KEY or os.getenv("OPENAI_API_KEY")

        if (provider in ["grok", "groq"] and grok_key) or (provider == "openai" and openai_key):
            try:
                from openai import OpenAI
                api_key = grok_key if (provider in ["grok", "groq"] and grok_key) else openai_key
                
                # Auto-detect Groq vs X.AI vs OpenAI based on key prefix
                if api_key.startswith("gsk_"):
                    base_url = "https://api.groq.com/openai/v1"
                    model_name = "llama-3.3-70b-versatile"
                elif api_key.startswith("xai-"):
                    base_url = "https://api.x.ai/v1"
                    model_name = "grok-beta"
                else:
                    base_url = "https://api.x.ai/v1" if provider in ["grok", "groq"] else "https://api.openai.com/v1"
                    model_name = "grok-beta" if provider in ["grok", "groq"] else "gpt-4o-mini"

                # Hard timeout so hung provider calls never freeze the dashboard/API
                client = OpenAI(api_key=api_key, base_url=base_url, timeout=12.0, max_retries=0)

                # Try primary model call
                try:
                    response = client.chat.completions.create(
                        model=model_name,
                        messages=[
                            {"role": "system", "content": system_instruction},
                            {"role": "user", "content": prompt}
                        ],
                        temperature=0.7,
                        timeout=12.0,
                    )
                    return response.choices[0].message.content
                except Exception as model_err:
                    # Fallback model attempt if specific model name wasn't found
                    if api_key.startswith("gsk_"):
                        fallback_model = "llama-3.1-8b-instant"
                    elif api_key.startswith("xai-"):
                        fallback_model = "grok-2-latest"
                    else:
                        fallback_model = "grok-2-latest" if provider in ["grok", "groq"] else "gpt-4o-mini"
                    response = client.chat.completions.create(
                        model=fallback_model,
                        messages=[
                            {"role": "system", "content": system_instruction},
                            {"role": "user", "content": prompt}
                        ],
                        temperature=0.7,
                        timeout=12.0,
                    )
                    return response.choices[0].message.content

            except Exception as e:
                logger.warning(f"Grok/Groq API call failed: {str(e)}. Falling back to Heuristic Engine.")

        # 2. Google Gemini API Provider
        gemini_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY")
        if provider == "gemini" and gemini_key:
            try:
                import requests
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={gemini_key}"
                headers = {"Content-Type": "application/json"}
                payload = {
                    "contents": [{
                        "parts": [{"text": f"{system_instruction}\n\n{prompt}"}]
                    }]
                }
                res = requests.post(url, json=payload, headers=headers, timeout=15)
                if res.status_code == 200:
                    data = res.json()
                    candidates = data.get("candidates", [])
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts", [])
                        if parts:
                            return parts[0].get("text", "")
            except Exception as e:
                logger.warning(f"Gemini API call failed: {str(e)}. Falling back to Heuristic Engine.")

        # Default Fallback: Smart Heuristic Engine
        return None
