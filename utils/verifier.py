import os
import json
import re
import requests
from dotenv import load_dotenv
from utils.web_search import search_web

load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")


def extract_json(text):
    try:
        return json.loads(text)
    except:
        pass

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except:
            pass

    return None


def verify_claim(claim):
    search_results = search_web(claim)

    evidence = ""
    first_source = ""

    for r in search_results[:5]:
        title = r.get("title", "")
        snippet = r.get("snippet", "")
        url = r.get("url", "")

        if not first_source and url:
            first_source = url

        evidence += f"""
Title: {title}
Snippet: {snippet}
URL: {url}
"""

    prompt = f"""
You are a strict fact-checking agent.

Claim:
{claim}

Web Evidence:
{evidence}

Decide whether the claim is Verified, Inaccurate, or False.

Return ONLY JSON. No markdown. No extra text.

Example:
{{
  "status": "Verified",
  "explanation": "The evidence supports the claim.",
  "correct_fact": "",
  "source": "https://example.com"
}}

JSON:
"""

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:8501",
                "X-Title": "Fact Check Agent"
            },
            json={
                "model": "openrouter/auto",
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0
            },
            timeout=60
        )

        data = response.json()

        if "error" in data:
            return {
                "status": "False",
                "explanation": "OpenRouter error: " + data["error"].get("message", ""),
                "correct_fact": "",
                "source": first_source
            }

        content = data["choices"][0]["message"]["content"]

        parsed = extract_json(content)

        if parsed:
            return parsed

        return {
            "status": "False",
            "explanation": "AI response was not valid JSON: " + content[:200],
            "correct_fact": "",
            "source": first_source
        }

    except Exception as e:
        return {
            "status": "False",
            "explanation": "Verification failed: " + str(e),
            "correct_fact": "",
            "source": first_source
        }