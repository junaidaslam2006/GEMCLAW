import pyautogui
import os
import subprocess
import time
import pyperclip
from pathlib import Path

# Safety Defaults
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.3

# Expand user path
USER_HOME = str(Path.home())

# App map — Windows-specific paths and commands
APP_MAP = {
    'chrome':        r'start chrome',
    'google chrome': r'start chrome',
    'firefox':       r'start firefox',
    'whatsapp':      r'start shell:AppsFolder\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App',
    'notepad':       r'notepad.exe',
    'calculator':    r'calc.exe',
    'calc':          r'calc.exe',
    'file explorer': r'explorer.exe',
    'explorer':      r'explorer.exe',
    'vs code':       r'code',
    'vscode':        r'code',
    'settings':      r'start ms-settings:',
    'spotify':       r'start spotify:',
    'edge':          r'start msedge',
    'paint':         r'mspaint.exe',
    'cmd':           r'cmd.exe',
    'terminal':      r'wt.exe',
    'task manager':  r'taskmgr.exe',
}

ALLOWED_PATHS = [
    os.path.join(USER_HOME, "Desktop"),
    os.path.join(USER_HOME, "Downloads"),
    os.path.join(USER_HOME, "Documents"),
    os.path.join(USER_HOME, "Pictures"),
    os.path.join(USER_HOME, "Videos"),
    os.path.join(USER_HOME, "Music"),
]

FORBIDDEN_PATHS = [
    "c:/windows/system32",
    "c:/windows",
    "regedit",
]

def is_path_safe(target_path):
    target = target_path.lower().replace("\\", "/")
    for forbidden in FORBIDDEN_PATHS:
        if forbidden in target:
            return False
    return True


def execute_action(action):
    """Execute a single action dict. Returns (success, message)."""
    action_type = action.get('type', '').upper()
    
    try:
        if action_type == 'CLICK':
            x = action.get('x', 0)
            y = action.get('y', 0)
            if x and y:
                pyautogui.click(int(x), int(y))
                return True, f"Clicked at ({x}, {y})"
            return False, "Missing coordinates"
            
        elif action_type == 'TYPE':
            text = action.get('text', '')
            if text:
                pyperclip.copy(text)
                time.sleep(0.1)
                pyautogui.hotkey('ctrl', 'v')
                return True, f"Typed: {text}"
            return False, "Missing text"
            
        elif action_type == 'OPEN_APP':
            app = action.get('app', '').lower().strip()
            if not app:
                return False, "Missing app name"
            
            # Try direct map first
            command = APP_MAP.get(app)
            if command:
                subprocess.Popen(command, shell=True)
                return True, f"Opened {app}"
            
            # Fallback: search in Windows Start Menu
            pyautogui.hotkey('win')
            time.sleep(0.8)
            pyperclip.copy(app)
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(0.8)
            pyautogui.press('enter')
            return True, f"Searched Start Menu for '{app}'"
                
        elif action_type == 'KEY_PRESS':
            keys_str = action.get('keys', '')
            if not keys_str:
                return False, "Missing keys"
            keys = [k.strip().lower() for k in keys_str.split('+')]
            pyautogui.hotkey(*keys)
            return True, f"Pressed {keys_str}"
            
        elif action_type == 'OPEN_FOLDER':
            path = action.get('path', '')
            if not path and action.get('text'):
                named_folder = action.get('text').strip()
                for ap in ALLOWED_PATHS:
                    if named_folder.lower() in ap.lower():
                        path = ap
                        break
            if not path:
                return False, "Missing path"
            if not is_path_safe(path):
                return False, "Path blocked for safety"
            subprocess.Popen(f'explorer "{path}"', shell=True)
            return True, f"Opened folder: {path}"
            
        elif action_type == 'SEARCH':
            text = action.get('text', '')
            if text:
                # Focus browser address bar and type
                pyautogui.hotkey('ctrl', 'l')
                time.sleep(0.3)
                pyperclip.copy(text)
                pyautogui.hotkey('ctrl', 'v')
                time.sleep(0.2)
                pyautogui.press('enter')
                return True, f"Searched: {text}"
            return False, "Missing search text"
            
        elif action_type == 'SCROLL':
            amount = action.get('y', -3)
            pyautogui.scroll(int(amount))
            return True, f"Scrolled {amount}"
            
        elif action_type == 'WAIT':
            seconds = action.get('seconds', 1)
            time.sleep(float(seconds))
            return True, f"Waited {seconds}s"
            
        else:
            return False, f"Unknown action type: {action_type}"
            
    except Exception as e:
        return False, f"Error: {str(e)}"


def execute_plan(action_plan):
    """Execute a list of actions sequentially."""
    if not action_plan:
        return True, []
        
    results = []
    for i, action in enumerate(action_plan):
        print(f"      Executing action {i+1}/{len(action_plan)}: {action.get('type', '?')}")
        success, msg = execute_action(action)
        results.append(msg)
        if not success:
            print(f"      [FAILED] {msg}")
            # Don't break — try remaining actions
    return True, results
