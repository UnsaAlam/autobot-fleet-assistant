"""
AI Analyzer Module
Leverages Groq LLM (Llama 3) to analyze daily interaction logs
and automatically extract business operations statistics in simple business language.
"""

import json
from groq import Groq

def analyze_conversations_with_ai(logs: list, api_key: str) -> dict:
    """
    Feed customer chat interactions to Groq LLM to extract operational metrics
    and compile the concise operations summary sentence automatically.
    """
    # Empty logs fallback (returns clean zeroed-out stats)
    empty_stats = {
        "enquiries": 0,
        "bookings_confirmed": 0,
        "workshop_jobs": 0,
        "extensions": 0,
        "accidents": 0,
        "escalations": 0,
        "summary": "Today: 0 enquiries, 0 bookings confirmed, 0 workshop jobs scheduled, 0 payment extensions requested, 0 accident cases reported, 0 urgent escalations."
    }

    if not logs:
        return empty_stats


    # Format logs as structured dialogue text for the LLM
    logs_text = ""
    for idx, log in enumerate(logs, 1):
        logs_text += f"[{idx}] Timestamp: {log.get('timestamp')}\n"
        logs_text += f"Customer ({log.get('user')}): {log.get('message')}\n"
        logs_text += f"AutoBot Reply: {log.get('reply')}\n"
        logs_text += "-" * 40 + "\n"

    system_prompt = """You are an expert operations analyst for AutoBot, a vehicle rental and workshop logistics business in Melbourne, Australia.
Your task is to analyze the daily customer chat logs and extract exact count metrics.

You MUST extract these specific keys:
1. `enquiries`: Total customer enquiries or general rate questions.
2. `bookings_confirmed`: Count of confirmed car rental bookings or booking requests.
3. `workshop_jobs`: Count of scheduled workshop repairs or servicing jobs.
4. `extensions`: Count of payment extensions or outstanding billing discussions.
5. `accidents`: Count of accident cases, collisions, or damages reported.
6. `escalations`: Count of urgent customer complaints or cases needing immediate manager attention.
7. `summary`: A concise, single-sentence summary of the day written in simple business language, strictly in this format:
   "Today: X enquiries, Y bookings confirmed, Z workshop jobs scheduled, A payment extensions requested, B accident case(s) reported, C urgent escalations."
   (Use proper singular/plural terms based on counts, e.g. "1 accident case reported" vs "2 accident cases reported").

Return your response strictly as a valid JSON object. Do not include any explanation or markdown formatting in your response.
"""

    user_prompt = f"""Here are today's customer chat interactions:

{logs_text}

Analyze and return the structured JSON report.
"""

    if not api_key:
        return empty_stats

    try:
        client = Groq(api_key=api_key)
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            model="llama-3.1-8b-instant",
            temperature=0.0,
            response_format={"type": "json_object"}
        )
        
        result_text = chat_completion.choices[0].message.content
        extracted_data = json.loads(result_text)
        
        # Verify keys are present
        required_keys = ["enquiries", "bookings_confirmed", "workshop_jobs", "extensions", "accidents", "escalations", "summary"]
        for key in required_keys:
            if key not in extracted_data:
                # Set fallback for specific missing keys
                if key == "summary":
                    enq = extracted_data.get("enquiries", 0)
                    bks = extracted_data.get("bookings_confirmed", 0)
                    wks = extracted_data.get("workshop_jobs", 0)
                    ext = extracted_data.get("extensions", 0)
                    acc = extracted_data.get("accidents", 0)
                    esc = extracted_data.get("escalations", 0)
                    extracted_data["summary"] = f"Today: {enq} enquiries, {bks} bookings confirmed, {wks} workshop jobs scheduled, {ext} payment extensions requested, {acc} accident case{'s' if acc != 1 else ''} reported, {esc} urgent escalations."
                else:
                    extracted_data[key] = 0
                    
        return extracted_data
        
    except Exception as e:
        print(f"Error calling Groq analyzer: {e}")
        # Rule-based fallback if API has an error
        return empty_stats
