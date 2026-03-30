import json
import time
from typing import List, Dict, Any
from ai_client import AIClient

class OutlineGenerator:
    def __init__(self, ai_client: AIClient):
        self.ai_client = ai_client

    def parse_json_response(self, text: str) -> Dict[str, Any]:
        """Attempts to extract JSON from a markdown response."""
        try:
            # Sometime LLMs wrap in ```json ... ```
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            return json.loads(text)
        except json.JSONDecodeError as e:
            print(f"Failed to parse JSON. Raw response:\n{text}")
            raise e

    def generate_default_outline(self, title: str) -> Dict[str, Any]:
        """Generates a default 12-chapter outline with 3-7 subchapters each."""
        prompt = f"""
You are an expert author and editor. The user wants to write a comprehensive book titled "{title}".
Create a detailed book outline with EXACTLY 12 chapters. 
Each chapter MUST have between 3 and 7 subchapters.
You MUST return ONLY a valid JSON object matching this schema. NO markdown formatting, NO extra conversational text.

Schema:
{{
  "title": "{title}",
  "chapters": [
    {{
      "chapter_number": 1,
      "chapter_title": "Title of Chapter 1",
      "subchapters": [
        {{
          "subchapter_number": "1.1",
          "subchapter_title": "Title of Subchapter 1.1",
          "description": "A very brief sentence about what this subchapter covers to guide the writer."
        }}
        // ... more subchapters
      ]
    }}
    // ... exactly 12 chapters
  ]
}}
"""
        response = self.ai_client.generate_text(
            prompt=prompt,
            system_prompt="You are a JSON-only API that strictly outputs book outlines.",
            max_retries=3
        )
        return self.parse_json_response(response)

    def generate_custom_outline(self, title: str, instructions: str) -> Dict[str, Any]:
         """Generates an outline based on custom user instructions (List by AI)."""
         prompt = f"""
You are an expert author. The user wants to write a book titled "{title}".
The user has provided the following custom instructions for how the book should be structured, its style, and its content:
---
Instructions: {instructions}
---

Based STRICTLY on these instructions, generate a comprehensive book outline.
Unless the user explicitly states otherwise, aim for a substantial book structure (e.g., around 10-15 chapters, 3-5 subchapters each).

You MUST return ONLY a valid JSON object matching this schema:
{{
  "title": "{title}",
  "chapters": [
    {{
      "chapter_number": 1,
      "chapter_title": "Chapter Title",
      "subchapters": [
        {{
          "subchapter_number": "1.1",
          "subchapter_title": "Subchapter Title",
          "description": "Brief instruction on what to write here."
        }}
      ]
    }}
  ]
}}
"""
         response = self.ai_client.generate_text(
            prompt=prompt,
            system_prompt="You are a JSON-only API that strictly outputs formatted book outlines based on user instructions.",
            max_retries=3
         )
         return self.parse_json_response(response)

class ContentExpander:
    def __init__(self, ai_client: AIClient):
        self.ai_client = ai_client
        
    def generate_subchapter_content(self, book_title: str, chapter_title: str, subchapter_title: str, description: str, global_instructions: str = "") -> str:
        """Generates extensive content for a single subchapter."""
        
        prompt = f"""
Write the full content for a subchapter of a book.

Book Title: {book_title}
Current Chapter: {chapter_title}
Subchapter Head: {subchapter_title}
Subchapter Focus/Description: {description}

Global Formatting or Style Instructions: {global_instructions if global_instructions else "Write in a professional, engaging, and highly detailed manner."}

REQUIREMENTS:
1. Write AT LEAST 800 - 1500 words for this subchapter to ensure the final book is very long (aiming for 60+ pages total).
2. Dive extremely deep into the topic. Use examples, case studies, theoretical background, or narrative elements as appropriate.
3. DO NOT output the Chapter or Subchapter title itself (I already have them). Just start writing the core text/paragraphs directly.
4. Format using basic markdown (only paragraphs and **bold** text). Do not use `#` headers.
"""
        try:
             # Add a small delay BEFORE generating to respect rate limits (e.g., 15 RPM for some Free APIs)
             time.sleep(4) 
             return self.ai_client.generate_text(
                 prompt=prompt,
                 system_prompt="You are an expert, verbose ghostwriter. You write extremely long, detailed, and high-quality book chapters.",
                 max_retries=5,
                 delay_seconds=10 # Longer delay for retries to handle rate limits
             )
        except Exception as e:
             print(f"\n[!] Failed to generate content for {subchapter_title}: {e}")
             return f"[Error: Failed to generate content for {subchapter_title} after multiple retries.]\n\n"
