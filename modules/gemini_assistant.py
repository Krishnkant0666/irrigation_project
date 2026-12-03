from dotenv import load_dotenv
from google import genai
import os
import json

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def understand_user_command(user_message):
    prompt = f"""
You are an AI assistant for an irrigation design system.

Convert the user message into JSON only.

Allowed actions:
1. change_crop
2. change_pump
3. change_pipe_material
4. unknown

User message:
{user_message}

Return ONLY valid JSON.

Examples:

{{"action":"change_crop","crop":"wheat"}}

{{"action":"change_pump","pump_hp":7}}

{{"action":"change_pipe_material","material":"HDPE"}}

If the user writes:
Increase pump to 7 HP

Return:
{{"action":"change_pump","pump_hp":7}}
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        text = response.text.strip()
        text = text.replace("```json", "")
        text = text.replace("```", "")
        text = text.strip()

        return json.loads(text)

    except Exception as e:
        return {
            "action": "unknown",
            "error": str(e)
        }