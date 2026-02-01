import os
import google.generativeai as genai

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

STAGES = {
    1: "New Lead",
    2: "Contacted",
    3: "Qualified",
    4: "Warm Lead",
    5: "Negotiation",
    6: "Hot Lead (Ready to Buy)"
}

MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")

def classify_stage(text):
    prompt = (
        "Classify the user message into ONE of the following stages by returning only the stage number:\n"
        "1 – New Lead\n2 – Contacted\n3 – Qualified\n4 – Warm Lead\n5 – Negotiation\n6 – Hot Lead (Ready to Buy)\n\n"
        f"Message: {text}\n\nReturn only the number."
    )
    try:
        model = genai.GenerativeModel(MODEL)
        out = model.generate_content(prompt, generation_config={"max_output_tokens": 8, "temperature": 0.0})
        if out and getattr(out, "text", None):
            s = out.text.strip()
            for ch in s:
                if ch.isdigit() and int(ch) in STAGES:
                    return STAGES[int(ch)]
    except Exception:
        pass
    return STAGES[1]
