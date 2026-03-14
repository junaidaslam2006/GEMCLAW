import mss
import mss.tools
from PIL import Image
import io
import base64

def capture_screen_base64():
    """Captures the primary monitor and returns a base64 encoded string of the JPEG."""
    with mss.mss() as sct:
        # Get information of the primary monitor
        monitor = sct.monitors[1]
        
        # Capture the screen
        sct_img = sct.grab(monitor)
        
        # Convert to PIL Image
        img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
        
        # Resize to save token/bandwidth (e.g. max 1080p width)
        max_width = 1920
        if img.width > max_width:
             ratio = max_width / img.width
             new_size = (max_width, int(img.height * ratio))
             img = img.resize(new_size, Image.Resampling.LANCZOS)
        
        # Save to bytes
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=70)
        img_bytes = buffer.getvalue()
        
        # Return base64 string
        return base64.b64encode(img_bytes).decode('utf-8')

def capture_screen_pil():
    """Captures the screen and returns a PIL Image."""
    with mss.mss() as sct:
         monitor = sct.monitors[1]
         sct_img = sct.grab(monitor)
         img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
         return img
