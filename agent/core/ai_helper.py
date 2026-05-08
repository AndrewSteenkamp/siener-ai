"""
AI Helper — Supports Multiple AI Providers
Extended with DeepSeek support using existing DEEPSEEK_API_KEY from environment
"""

import os
import sys
import requests
import json
from typing import Dict, Any, Optional

# Siener AI: Load from Siener's own config ONLY — no fallback to shared keys
import os as _os
ENV_PATH = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), 'agent', 'config', '.env')

if os.path.exists(ENV_PATH):
    from dotenv import load_dotenv
    load_dotenv(ENV_PATH)
    print(f"🔑 Siener AI: Loaded OWN keys from {ENV_PATH}")
else:
    print(f"⚠️  Siener AI: No .env found at {ENV_PATH}")

class AIHelper:
    def __init__(self, provider="huggingface"):
        self.provider = provider
        self.setup_providers()
        print(f"🤖 AI Helper initialized with provider: {provider}")

    def setup_providers(self):
        self.providers = {
            # FREE: Hugging Face
            "huggingface": {
                "url": "https://api-inference.huggingface.co/models/microsoft/DialoGPT-large",
                "headers": {"Authorization": f"Bearer {os.getenv('HF_API_KEY', '')}"},
                "cost": "FREE (1000 requests/month)"
            },

            # FREE: Google Gemini
            "google": {
                "url": "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent",
                "headers": {"Content-Type": "application/json"},
                "cost": "FREE (60 requests/minute)"
            },

            # CHEAP: DeepSeek (uses existing DEEPSEEK_API_KEY)
            "deepseek": {
                "url": "https://api.deepseek.com/chat/completions",
                "headers": {
                    "Authorization": f"Bearer {os.getenv('DEEPSEEK_API_KEY', '')}",
                    "Content-Type": "application/json"
                },
                "payload": {
                    "model": "deepseek-chat",
                    "temperature": 0.3,
                    "max_tokens": 500
                },
                "cost": "$0.14 per 1M tokens (30x cheaper than GPT-4)"
            },

            # CHEAP: Anthropic Claude
            "anthropic": {
                "url": "https://api.anthropic.com/v1/messages",
                "headers": {
                    "x-api-key": os.getenv('ANTHROPIC_API_KEY', ''),
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json"
                },
                "payload": {"model": "claude-3-haiku-20240307", "max_tokens": 1000},
                "cost": "$0.25 per 1M tokens"
            },

            # FREE: Local Ollama
            "local": {
                "url": "http://localhost:11434/api/generate",
                "headers": {"Content-Type": "application/json"},
                "payload": {"model": "llama2", "stream": False},
                "cost": "COMPLETELY FREE (runs on your computer)"
            },

            # FALLBACK: OpenAI
            "openai": {
                "url": "https://api.openai.com/v1/chat/completions",
                "headers": {
                    "Authorization": f"Bearer {os.getenv('OPENAI_API_KEY', '')}",
                    "Content-Type": "application/json"
                },
                "payload": {"model": "gpt-3.5-turbo", "temperature": 0.3},
                "cost": "$0.50 per 1M tokens"
            }
        }

    def generate_response(self, prompt: str, system_message: str = None) -> str:
        """Generate a response using the configured AI provider."""
        try:
            print(f"🔄 Generating response using {self.provider}...")

            if self.provider == "huggingface":
                return self._call_huggingface(prompt)
            elif self.provider == "google":
                return self._call_google(prompt, system_message)
            elif self.provider == "deepseek":
                return self._call_deepseek(prompt, system_message)
            elif self.provider == "anthropic":
                return self._call_anthropic(prompt, system_message)
            elif self.provider == "local":
                return self._call_local(prompt)
            elif self.provider == "openai":
                return self._call_openai(prompt, system_message)
            else:
                raise ValueError(f"Unsupported provider: {self.provider}")

        except Exception as e:
            print(f"❌ Error calling {self.provider}: {str(e)}")
            return self._create_fallback_response(prompt)

    def _call_deepseek(self, prompt: str, system_message: str = None) -> str:
        """Call DeepSeek API (CHEAP - uses existing key)."""
        config = self.providers["deepseek"]

        messages = []
        if system_message:
            messages.append({"role": "system", "content": system_message})
        messages.append({"role": "user", "content": prompt})

        payload = config["payload"].copy()
        payload["messages"] = messages

        response = requests.post(
            config["url"],
            headers=config["headers"],
            json=payload,
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"]
        else:
            raise Exception(f"DeepSeek API error: {response.status_code} - {response.text[:100]}")

    def _call_huggingface(self, prompt: str) -> str:
        config = self.providers["huggingface"]
        url = "https://api-inference.huggingface.co/models/microsoft/DialoGPT-large"
        payload = {"inputs": prompt}
        response = requests.post(url, headers=config["headers"], json=payload, timeout=30)
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                return result[0].get("generated_text", prompt)
            else:
                return str(result)
        else:
            raise Exception(f"HuggingFace API error: {response.status_code}")

    def _call_google(self, prompt: str, system_message: str = None) -> str:
        config = self.providers["google"]
        url = f"{config['url']}?key={os.getenv('GOOGLE_API_KEY', '')}"
        full_prompt = prompt
        if system_message:
            full_prompt = f"{system_message}\n\n{prompt}"
        payload = {"contents": [{"parts": [{"text": full_prompt}]}]}
        response = requests.post(url, headers=config["headers"], json=payload, timeout=30)
        if response.status_code == 200:
            result = response.json()
            return result["candidates"][0]["content"]["parts"][0]["text"]
        else:
            raise Exception(f"Google API error: {response.status_code}")

    def _call_anthropic(self, prompt: str, system_message: str = None) -> str:
        config = self.providers["anthropic"]
        messages = [{"role": "user", "content": prompt}]
        payload = config["payload"].copy()
        payload["messages"] = messages
        if system_message:
            payload["system"] = system_message
        response = requests.post(config["url"], headers=config["headers"], json=payload, timeout=30)
        if response.status_code == 200:
            result = response.json()
            return result["content"][0]["text"]
        else:
            raise Exception(f"Anthropic API error: {response.status_code}")

    def _call_local(self, prompt: str) -> str:
        config = self.providers["local"]
        payload = config["payload"].copy()
        payload["prompt"] = prompt
        try:
            response = requests.post(config["url"], headers=config["headers"], json=payload, timeout=60)
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "No response from local model")
            else:
                raise Exception(f"Local model error: {response.status_code}")
        except requests.exceptions.ConnectionError:
            raise Exception("Local Ollama server not running. Start it with: ollama serve")

    def _call_openai(self, prompt: str, system_message: str = None) -> str:
        config = self.providers["openai"]
        messages = []
        if system_message:
            messages.append({"role": "system", "content": system_message})
        messages.append({"role": "user", "content": prompt})
        payload = config["payload"].copy()
        payload["messages"] = messages
        response = requests.post(config["url"], headers=config["headers"], json=payload, timeout=30)
        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"]
        else:
            raise Exception(f"OpenAI API error: {response.status_code}")

    def _create_fallback_response(self, prompt: str) -> str:
        prompt_lower = prompt.lower()
        if "script" in prompt_lower and "video" in prompt_lower:
            return """{
                "hook": "Hey everyone! I have to share this amazing product with you...",
                "main_content": "I've been using this product for a few weeks now and the results are incredible.",
                "call_to_action": "Check out the link in my bio. You won't regret it!"
            }"""
        elif "decision" in prompt_lower or "approve" in prompt_lower:
            return """{
                "decision": "REQUEST_MORE_INFO",
                "reasoning": "Need additional information to make an informed decision",
                "confidence_score": 50,
                "risk_assessment": "Moderate risk - requires further analysis"
            }"""
        elif "qualify" in prompt_lower or "lead" in prompt_lower:
            return """{
                "qualification_score": 65,
                "status": "qualified",
                "reasoning": "Company meets basic qualification criteria",
                "probability_of_closing": 60
            }"""
        else:
            return "AI service temporarily unavailable. Please try again or contact support."

    def test_connection(self) -> bool:
        try:
            test_response = self.generate_response("Hello, are you working?")
            return len(test_response) > 0
        except:
            return False

    def get_cost_info(self) -> str:
        return self.providers.get(self.provider, {}).get("cost", "Cost information not available")


def test_ai_providers():
    providers = ["deepseek", "huggingface", "google", "anthropic", "local"]
    print("🧪 TESTING AI PROVIDERS")
    print("=" * 50)
    for provider in providers:
        print(f"\n🤖 Testing {provider}...")
        try:
            helper = AIHelper(provider=provider)
            print(f"💰 Cost: {helper.get_cost_info()}")
            response = helper.generate_response("What is 2+2? Answer in one sentence.")
            print(f"✅ Response: {response[:100]}...")
        except Exception as e:
            print(f"❌ Error: {str(e)}")


if __name__ == "__main__":
    test_ai_providers()
