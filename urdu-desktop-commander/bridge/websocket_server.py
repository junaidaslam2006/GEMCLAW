import asyncio
import websockets
import json
import traceback
from screenshot import capture_screen_base64
from executor import execute_plan
from gemini_client import generate_action_plan, recognize_speech

# Try importing pygame, but don't crash if it fails
try:
    import pygame
    pygame.init()
    HAS_PYGAME = True
except Exception:
    HAS_PYGAME = False
    print("[!] pygame not available — TTS audio playback disabled")

# Session context memory
CONTEXT = {
    "last_app_opened": "",
    "last_folder_opened": "",
    "active_window": "",
    "last_action": "",
    "last_3_commands": []
}


async def handle_connection(websocket):
    print("[+] Dashboard connected!")
    audio_buffer = bytearray()

    try:
        async for message in websocket:
            if isinstance(message, str):
                try:
                    data = json.loads(message)
                except json.JSONDecodeError:
                    continue

                event = data.get("type")

                if event == "stop_recording":
                    mime = data.get("mimeType", "audio/webm")
                    if audio_buffer:
                        size_kb = len(audio_buffer) / 1024
                        print(f"[*] Received {size_kb:.1f} KB of audio, processing...")
                        await process_audio_command(websocket, bytes(audio_buffer), mime)
                        audio_buffer = bytearray()
                    else:
                        print("[!] stop_recording received but no audio buffered")
                        await websocket.send(json.dumps({
                            "type": "error",
                            "message": "No audio received. Try speaking louder or longer."
                        }))
                        await websocket.send(json.dumps({"type": "status", "status": "CONNECTED"}))

            elif isinstance(message, bytes):
                audio_buffer.extend(message)

    except websockets.exceptions.ConnectionClosed:
        print("[-] Dashboard disconnected.")
    except Exception as e:
        print(f"[!] WebSocket error: {e}")
        traceback.print_exc()


async def process_audio_command(websocket, audio_bytes, mime_type):
    """
    Core Loop: LISTEN → DO → DONE
    """
    try:
        # ─── STEP 1: LISTEN (Speech-to-Text) ───
        await websocket.send(json.dumps({"type": "status", "status": "THINKING"}))
        print("[1/3] LISTEN — Transcribing audio via Gemini...")

        transcript = recognize_speech(audio_bytes, sample_rate=16000, mime_type=mime_type)

        if not transcript:
            print("      [!] No transcript returned")
            await websocket.send(json.dumps({
                "type": "error",
                "message": "Could not understand audio. Please try again."
            }))
            await websocket.send(json.dumps({"type": "status", "status": "CONNECTED"}))
            return

        print(f"      Transcript: \"{transcript}\"")

        # Send transcript to UI
        await websocket.send(json.dumps({
            "type": "transcript",
            "text": transcript
        }))

        # Update context
        CONTEXT["last_3_commands"].append(transcript)
        if len(CONTEXT["last_3_commands"]) > 3:
            CONTEXT["last_3_commands"].pop(0)

        # ─── STEP 2: DO (Screenshot + Vision → Actions) ───
        print("[2/3] DO — Taking screenshot + asking Gemini for actions...")

        screenshot_b64 = capture_screen_base64()
        print(f"      Screenshot captured ({len(screenshot_b64) // 1024} KB)")

        plan = generate_action_plan(screenshot_b64, transcript, CONTEXT)

        understood = plan.get('understood', '?')
        actions = plan.get('actions', [])
        reply_text = plan.get('urdu_reply', 'Done!')

        print(f"      Understood: {understood}")
        print(f"      Plan: {len(actions)} action(s)")
        print(f"      Reply: {reply_text}")

        # Tell UI we're executing
        await websocket.send(json.dumps({
            "type": "status",
            "status": "EXECUTING",
            "action": understood
        }))

        # Execute the actions
        if actions:
            success, results = execute_plan(actions)
            for r in results:
                print(f"      → {r}")
        else:
            print("      (No actions to execute)")

        # Update context
        for action in actions:
            atype = action.get("type", "").upper()
            if atype == "OPEN_APP":
                CONTEXT["last_app_opened"] = action.get("app", "")
                CONTEXT["last_action"] = "OPEN_APP"
            elif atype == "OPEN_FOLDER":
                CONTEXT["last_folder_opened"] = action.get("path", "")
                CONTEXT["last_action"] = "OPEN_FOLDER"
            else:
                CONTEXT["last_action"] = atype

        # ─── STEP 3: DONE ───
        print(f"[3/3] DONE — Sending reply to dashboard")

        await websocket.send(json.dumps({
            "type": "completed",
            "reply": reply_text
        }))
        await websocket.send(json.dumps({"type": "status", "status": "CONNECTED"}))
        print("      ✓ Ready for next command.\n")

    except Exception as e:
        print(f"[!] Error in process_audio_command: {e}")
        traceback.print_exc()
        try:
            await websocket.send(json.dumps({
                "type": "error",
                "message": f"Backend error: {str(e)[:100]}"
            }))
            await websocket.send(json.dumps({"type": "status", "status": "CONNECTED"}))
        except Exception:
            pass


async def start_server():
    print("[✓] WebSocket Server starting on ws://localhost:8765")
    async with websockets.serve(handle_connection, "localhost", 8765):
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(start_server())
