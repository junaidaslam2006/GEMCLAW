import os
import sys
import asyncio
from dotenv import load_dotenv

# Add bridge dir to path so imports work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
from websocket_server import start_server

async def main():
    print("=" * 50)
    print("  Urdu Desktop Commander — Starting Bridge")
    print("=" * 50)

    # Load .env from project root (one level up from bridge/)
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env')
    load_dotenv(os.path.abspath(env_path))

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print()
        print("[ERROR] GEMINI_API_KEY not found!")
        print(f"  Please set it in: {os.path.abspath(env_path)}")
        print(f"  Example: GEMINI_API_KEY=AIzaSy...")
        print()
        return

    print(f"[✓] API Key loaded: {api_key[:10]}...")

    # Initialize models
    success = config.select_best_models()
    if not success:
        print("[!] Model selection had issues but continuing with fallbacks...")

    print()
    print("=" * 50)
    print("  Bridge is RUNNING")
    print("  WebSocket: ws://localhost:8765")
    print("  Waiting for dashboard to connect...")
    print("=" * 50)
    print()

    # Start WebSocket server
    await start_server()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[!] Shutting down...")
