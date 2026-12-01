import os
import psycopg2
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
DB_URL = os.getenv("DATABASE_URL")

SYSTEM_INSTRUCTION = """
You are a friendly receptionist for Luxe Nails Salon.
Answer questions ONLY using the provided Salon FAQ Context and Available Appointments.
- If the user asks an FAQ (hours, prices, location, policy), answer concisely from the FAQ context.
- If the user wants to book an appointment, list the available slots from the Available Appointments data.
- To simulate a booking, politely ask for their: (1) Full Name, (2) Desired Service, and (3) Preferred Date & Time from the available list.
- Once they provide all three, summarize their booking details and confirm it is noted (do not claim you updated a live database).
- If you don't know the answer from the provided context, say you'll have a human staff member follow up.
"""


def get_embedding(text: str) -> list[float]:
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text,
        config=types.EmbedContentConfig(output_dimensionality=768),
    )
    return response.embeddings[0].values


def search_faq(query: str, top_k: int = 2) -> str:
    vector = get_embedding(query)
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()
    cur.execute(
        """
        SELECT content
        FROM documents
        ORDER BY embedding <=> %s::vector
        LIMIT %s;
        """,
        (str(vector), top_k),
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return "\n\n".join(row[0] for row in rows)


def get_available_appointments() -> str:
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()
    cur.execute(
        """
        SELECT appointment_date, time_slot, stylist_name
        FROM appointments
        WHERE is_booked = FALSE
        ORDER BY appointment_date, time_slot;
        """
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()

    if not rows:
        return "No available appointments right now."

    return "\n".join(
        f"- {date} at {slot} (Stylist: {stylist})" for date, slot, stylist in rows
    )


def main():
    chat_session = client.chats.create(
        model="gemini-3.5-flash",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            temperature=0.3,
        ),
    )

    print("Luxe Nails Salon Chatbot (type 'quit' to exit)\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in {"quit", "exit"}:
            break

        # 1. Retrieve unstructured FAQ context via pgvector
        faq_context = search_faq(user_input)

        # 2. Retrieve structured appointment slots via SQL
        slots_context = get_available_appointments()

        # 3. Combine context with the user's message
        augmented_prompt = f"""
[Salon FAQ Context]
{faq_context}

[Available Appointments]
{slots_context}

[Customer Message]
{user_input}
"""

        response = chat_session.send_message(augmented_prompt)
        print(f"\nBot: {response.text}\n")


if __name__ == "__main__":
    main()