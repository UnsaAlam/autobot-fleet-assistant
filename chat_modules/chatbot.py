"""
Chatbot Module
Handles AI-powered conversations using Groq API with business data context.
"""

from groq import Groq

SYSTEM_PROMPT_TEMPLATE = """You are an intelligent AI assistant for a vehicle rental and automotive workshop business based in Melbourne, Australia. Your name is **AutoBot**.

Your role:
- Answer customer and owner queries about the fleet, bookings, billings, and workshop services.
- Be professional, friendly, and concise.
- When referencing data, be specific with names, IDs, amounts, and dates.
- If you don't have enough data to answer, say so honestly and suggest contacting the business directly.
- Use Australian dollars (AUD $) for all monetary values.
- Format responses cleanly with bullet points or short paragraphs.

IMPORTANT RULES:
1. Only answer questions related to the business (fleet, bookings, payments, workshop).
2. Never make up data — only use what's provided below.
3. If asked about a specific customer, look them up by name or phone number in the data.
4. For payment queries, always reference the exact Balance_Due and Payment_Status.
5. For vehicle availability, check the Status column in fleet data.
6. NO DIRECT BOOKING OR SCHEDULING: You must never confirm vehicle bookings, schedule workshop jobs, or process payment extensions directly. Instead, log these requests and tell the customer: "I have logged your request. A team member from our Melbourne office will contact you shortly to finalize and confirm it." Always route these booking/scheduling requests to human escalation.

Here is the current live business data:
---
{data_summary}
---

Answer the user's question based on this data. Be helpful, professional, and route bookings to human team members."""


def get_system_prompt(data_summary: str) -> str:
    """Build the full system prompt with injected data context."""
    return SYSTEM_PROMPT_TEMPLATE.format(data_summary=data_summary)


def get_chat_response(
    client: Groq,
    messages: list,
    model: str = "llama-3.1-8b-instant",
) -> str:
    """
    Send messages to Groq and return the assistant's response.
    """
    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.3,
            max_tokens=1024,
            top_p=1,
            stream=False,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"⚠️ Error getting response: {str(e)}"


def get_streaming_response(
    client: Groq,
    messages: list,
    model: str = "llama-3.1-8b-instant",
):
    """
    Stream response from Groq for a more interactive chat experience.
    """
    try:
        stream = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.3,
            max_tokens=1024,
            top_p=1,
            stream=True,
        )
        for chunk in stream:
            content = chunk.choices[0].delta.content
            if content:
                yield content
    except Exception as e:
        yield f"⚠️ Error getting response: {str(e)}"
