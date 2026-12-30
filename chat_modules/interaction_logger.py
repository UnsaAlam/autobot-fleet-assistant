"""
Interaction Logger Module
Logs customer chat history to a persistent local JSON file,
completely clean of non-production log entries.
"""

import os
import json
from datetime import datetime

LOG_FILE = "chat_interactions.json"

def log_chat_interaction(user_name: str, message: str, reply: str):
    """
    Log a customer chat interaction with a timestamp to the JSON file.
    """
    interaction = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "user": user_name,
        "message": message,
        "reply": reply
    }
    
    interactions = []
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                interactions = json.load(f)
        except Exception:
            interactions = []
            
    interactions.append(interaction)
    
    try:
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            json.dump(interactions, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"Error logging interaction: {e}")

def get_today_interactions() -> list:
    """
    Fetch all logged interactions for today. Returns empty list if no logs exist.
    """
    interactions = []
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                interactions = json.load(f)
        except Exception:
            interactions = []
            
    today_str = datetime.now().strftime("%Y-%m-%d")
    today_logs = [log for log in interactions if log.get("timestamp", "").startswith(today_str)]
    
    return today_logs

def clear_logs():
    """
    Reset interaction logs back to empty.
    """
    if os.path.exists(LOG_FILE):
        try:
            os.remove(LOG_FILE)
        except Exception:
            pass
