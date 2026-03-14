import os
import google.generativeai as genai

# Models - will be set by select_best_models()
MODEL_VISION = None
MODEL_LIVE_STT = None
MODEL_TTS = None

def select_best_models():
    """Auto-select the best free Gemini models and configure the SDK."""
    global MODEL_VISION, MODEL_LIVE_STT, MODEL_TTS
    
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("[!] WARNING: GEMINI_API_KEY not found in environment.")
        return False

    # Configure the SDK globally
    genai.configure(api_key=api_key)
    print(f"[✓] Gemini API configured with key: {api_key[:8]}...")
    
    try:
        models = list(genai.list_models())
        print(f"[✓] Found {len(models)} available models")
        
        # Find models that support generateContent
        gen_models = [m for m in models if 'generateContent' in m.supported_generation_methods]
        
        # Pick the best vision/reasoning model
        best = None
        for name_fragment in ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.5-pro"]:
            best = next((m.name for m in gen_models if name_fragment in m.name), None)
            if best:
                break
        if not best and gen_models:
            best = gen_models[0].name
             
        MODEL_VISION = best or "models/gemini-2.0-flash"
        MODEL_LIVE_STT = best or "models/gemini-2.0-flash"
        MODEL_TTS = best or "models/gemini-2.0-flash"
        
        print(f"[✓] Vision Model:  {MODEL_VISION}")
        print(f"[✓] STT Model:     {MODEL_LIVE_STT}")
        print(f"[✓] TTS Model:     {MODEL_TTS}")
        return True
        
    except Exception as e:
        print(f"[!] Error fetching models: {e}")
        # Fallback to known good model
        MODEL_VISION = "models/gemini-2.0-flash"
        MODEL_LIVE_STT = "models/gemini-2.0-flash"
        MODEL_TTS = "models/gemini-2.0-flash"
        print(f"[!] Using fallback: {MODEL_VISION}")
        return True
