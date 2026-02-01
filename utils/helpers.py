import re

def is_greeting(text):
    if not text:
        return False
    t = text.lower().strip()
    return any(g in t for g in ["hi", "hello", "hey", "good morning", "good evening", "hiya", "hii"])

def clean_text(text):
    if not text:
        return ""
    return re.sub(r"\s+", " ", text).strip()
