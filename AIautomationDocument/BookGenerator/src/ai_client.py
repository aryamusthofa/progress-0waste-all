import os
import time
from typing import Optional

try:
    from groq import Groq
except ImportError:
    Groq = None

try:
    from google import genai
except ImportError:
    genai = None

from dotenv import load_dotenv

load_dotenv()

class AIClient:
    def __init__(self, provider: str = "groq", api_key: Optional[str] = None, model: str = ""):
        self.provider = provider.lower()
        self.client = None
        
        if self.provider == "groq":
            if not Groq:
                raise ImportError("Groq is not installed. Please install it with `pip install groq`.")
            self.api_key = api_key or os.getenv("GROQ_API_KEY")
            if not self.api_key:
                raise ValueError("GROQ_API_KEY environment variable is missing.")
            self.client = Groq(api_key=self.api_key)
            self.model = model or "llama-3.3-70b-versatile"
            
        elif self.provider == "gemini":
            if not genai:
                raise ImportError("Google GenAI is not installed. Please install it with `pip install google-genai`.")
            self.api_key = api_key or os.getenv("GEMINI_API_KEY")
            if not self.api_key:
                raise ValueError("GEMINI_API_KEY environment variable is missing.")
            self.client = genai.Client(api_key=self.api_key)
            # Switch to flash for higher rate limits on free tiers
            self.model = model or "gemini-2.5-flash"
        else:
            raise ValueError(f"Unsupported AI provider: {provider}")

    @staticmethod
    def get_available_models(provider: str, api_key: str) -> list[str]:
        """Fetches a list of text generation models available for the given provider and key."""
        try:
            if provider.lower() == "groq":
                if not Groq: return []
                client = Groq(api_key=api_key)
                models = client.models.list()
                # Filter for text/chat models generally (basic heuristic)
                return [m.id for m in models.data if "whisper" not in m.id and "vision" not in m.id]
                
            elif provider.lower() == "gemini":
                if not genai: return []
                # Ensure the api key string is extremely clean
                clean_key = api_key.strip()
                os.environ["GEMINI_API_KEY"] = clean_key
                client = genai.Client(api_key=clean_key)
                # Filter models based on basic naming convention instead of deprecated attributes
                models = []
                for m in client.models.list():
                    name = m.name.replace("models/", "")
                    if "gemini" in name:
                        models.append(name)
                return models
        except Exception as e:
            print(f"Error fetching models for {provider}: {e}")
            return []
        
        return []

    def generate_text(self, prompt: str, system_prompt: Optional[str] = None, max_retries: int = 3, delay_seconds: int = 5) -> str:
        """Generates text from the chosen AI provider, handling basic retries."""
        for attempt in range(max_retries):
            try:
                if self.provider == "groq":
                    messages = []
                    if system_prompt:
                        messages.append({"role": "system", "content": system_prompt})
                    messages.append({"role": "user", "content": prompt})
                    
                    response = self.client.chat.completions.create(
                        messages=messages,
                        model=self.model,
                        temperature=0.7,
                    )
                    return response.choices[0].message.content
                    
                elif self.provider == "gemini":
                    contents = prompt
                    if system_prompt:
                        contents = f"System Instruction: {system_prompt}\n\nUser Query:\n{prompt}"
                        
                    response = self.client.models.generate_content(
                        model=self.model,
                        contents=contents,
                    )
                    return response.text
                    
            except Exception as e:
                error_msg = str(e)
                print(f"[{self.provider.upper()}] Error on attempt {attempt + 1}/{max_retries}: {error_msg}")
                if attempt < max_retries - 1:
                    # Exponential backoff for 429 Quota/Rate Limit Exhausted
                    current_delay = delay_seconds * (2 ** attempt)
                    if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                        # Force a longer delay if hitting hard limits
                        current_delay = max(current_delay, 60)
                        print(f"Rate limit hit. Forcing longer delay...")
                        
                    print(f"Retrying in {current_delay} seconds...")
                    time.sleep(current_delay)
                else:
                    raise Exception(f"Failed to generate text after {max_retries} attempts. Last error: {error_msg}")

if __name__ == "__main__":
    # Simple test
    print("Testing AI Client Initialization...")
    try:
        # Require .env to have the keys or pass them manually for testing if this is run directly
        client = AIClient(provider="gemini")
        print("Gemini client initialized. Ready.")
    except Exception as e:
         print(f"Skipping Gemini test: {e}")
         
    try:
        client = AIClient(provider="groq")
        print("Groq client initialized. Ready.")
    except Exception as e:
         print(f"Skipping Groq test: {e}")
