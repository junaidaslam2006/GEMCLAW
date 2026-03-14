import json
import base64
import traceback
import google.generativeai as genai
import config

# ──── SYSTEM PROMPT FOR VISION+REASONING ────
SYSTEM_PROMPT = """You are a PC control agent. The user gives voice commands (may be in Urdu, English, or a mix).
You receive a screenshot of their current PC screen along with their transcribed command.
You must return ONLY a valid JSON object — no extra text, no markdown, no code fences.

JSON format:
{
  "understood": "English translation/summary of the command",
  "urdu_reply": "Short reply confirming what you did (in English or Roman Urdu)",
  "actions": [
    {
      "type": "one of: CLICK, TYPE, OPEN_APP, KEY_PRESS, OPEN_FOLDER, SEARCH, SCROLL, WAIT",
      "x": 0,
      "y": 0,
      "text": "",
      "app": "",
      "path": "",
      "keys": "",
      "seconds": 0
    }
  ]
}

Action type reference:
- CLICK: Click at screen coordinates (x, y). Coordinates are pixel positions on the screenshot.
- TYPE: Type the text string (will be pasted via clipboard)
- OPEN_APP: Open application by name. Valid app names: chrome, firefox, whatsapp, notepad, calculator, file explorer, vs code, settings, spotify, edge, paint, cmd, terminal, task manager
- KEY_PRESS: Press keyboard shortcut using plus-separated keys. Examples: "alt+f4", "ctrl+c", "ctrl+v", "ctrl+s", "ctrl+t", "win+down", "enter", "alt+left"
- OPEN_FOLDER: Open a Windows folder path
- SEARCH: Type into browser address bar and press enter (browser must be open)
- SCROLL: Scroll mouse wheel. Positive y = up, negative y = down
- WAIT: Wait N seconds

Common command mappings:
'Chrome kholo' / 'Open Chrome'       → OPEN_APP chrome
'WhatsApp kholo' / 'Open WhatsApp'   → OPEN_APP whatsapp
'YouTube kholo' / 'Open YouTube'     → OPEN_APP chrome, then WAIT 2, then SEARCH youtube.com
'Band karo' / 'Close this'           → KEY_PRESS alt+f4
'Search karo [X]' / 'Search [X]'     → SEARCH X
'Likho [X]' / 'Type [X]'             → TYPE X
'Enter dabao' / 'Press enter'        → KEY_PRESS enter
'Copy karo' / 'Copy'                 → KEY_PRESS ctrl+c
'Paste karo' / 'Paste'               → KEY_PRESS ctrl+v
'Save karo' / 'Save'                 → KEY_PRESS ctrl+s
'Wapis jao' / 'Go back'              → KEY_PRESS alt+left
'Minimize karo' / 'Minimize'         → KEY_PRESS win+down
'Naya tab' / 'New tab'               → KEY_PRESS ctrl+t
'Desktop dikhao' / 'Show desktop'    → KEY_PRESS win+d

RULES:
1. Always return valid JSON. No markdown code fences. No explanation text.
2. Look at the screenshot to understand what is currently on screen.
3. If you can identify UI elements to click, provide pixel coordinates from the screenshot.
4. If you can't identify coordinates, use OPEN_APP or KEY_PRESS instead.
5. For opening websites: first OPEN_APP chrome, then WAIT 2, then SEARCH url.
6. If command is unclear, return empty actions array and ask in urdu_reply.
7. Keep actions minimal — don't add unnecessary steps.
"""


def generate_action_plan(screenshot_base64, transcript, context_dict):
    """
    Send screenshot + transcript + context to Gemini Vision model.
    Returns parsed JSON action plan dict.
    """
    if not config.MODEL_VISION:
        return {"understood": "Error", "urdu_reply": "Vision model not configured.", "actions": []}

    try:
        model = genai.GenerativeModel(
            model_name=config.MODEL_VISION,
            system_instruction=SYSTEM_PROMPT
        )

        context_str = (
            f"Session context:\n"
            f"- Last app opened: {context_dict.get('last_app_opened', 'none')}\n"
            f"- Last folder: {context_dict.get('last_folder_opened', 'none')}\n"
            f"- Last action: {context_dict.get('last_action', 'none')}\n"
            f"- Recent commands: {', '.join(context_dict.get('last_3_commands', []))}\n\n"
            f"User command: {transcript}"
        )

        response = model.generate_content(
            [
                {'mime_type': 'image/jpeg', 'data': screenshot_base64},
                context_str
            ],
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json",
            )
        )

        raw = response.text.strip()
        # Clean up any markdown artifacts
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1]  # remove first line
            if raw.endswith("```"):
                raw = raw[:-3]
            raw = raw.strip()

        result = json.loads(raw)
        return result

    except json.JSONDecodeError as e:
        print(f"[!] Gemini returned invalid JSON: {e}")
        print(f"    Raw response: {response.text[:200] if 'response' in dir() else 'N/A'}")
        return {
            "understood": "Error: Invalid response from AI",
            "urdu_reply": "AI ne galat response diya. Dobara try karein.",
            "actions": []
        }
    except Exception as e:
        print(f"[!] Gemini Vision error: {e}")
        traceback.print_exc()
        return {
            "understood": "Error processing command",
            "urdu_reply": f"Error: {str(e)[:80]}",
            "actions": []
        }


def recognize_speech(audio_bytes, sample_rate=16000, mime_type="audio/webm"):
    """
    Send audio bytes to Gemini for speech-to-text transcription.
    """
    if not config.MODEL_LIVE_STT:
        print("[!] STT model not configured")
        return ""

    # Normalize mime type — Gemini doesn't like codec params
    clean_mime = mime_type.split(";")[0].strip()  # "audio/webm;codecs=opus" → "audio/webm"

    try:
        model = genai.GenerativeModel(model_name=config.MODEL_LIVE_STT)

        response = model.generate_content([
            "Listen to this audio and transcribe exactly what is said. "
            "The speaker may use Urdu, English, or a mix of both (Roman Urdu). "
            "Return ONLY the transcribed text. No labels, no extra text, no formatting.",
            {
                "mime_type": clean_mime,
                "data": base64.b64encode(audio_bytes).decode('utf-8')
            }
        ])
        text = response.text.strip()
        # Remove any quotes that Gemini might wrap around the text
        if text.startswith('"') and text.endswith('"'):
            text = text[1:-1]
        return text

    except Exception as e:
        print(f"[!] Gemini STT error: {e}")
        traceback.print_exc()
        return ""
