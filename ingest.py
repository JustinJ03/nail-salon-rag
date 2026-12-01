import os
import psycopg2
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
DB_URL = os.getenv("DATABASE_URL")


def get_embedding(text: str) -> list[float]:
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text,
        config=types.EmbedContentConfig(output_dimensionality=768),
    )
    return response.embeddings[0].values


def ingest_markdown(filepath: str):
    with open(filepath, "r", encoding="utf-8") as f:
        raw_text = f.read()

    # Split into chunks by Markdown H2 headings
    chunks = [
        "## " + chunk.strip()
        for chunk in raw_text.split("## ")
        if chunk.strip()
    ]

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    # Clear old chunks so re-running doesn't duplicate data
    cur.execute("TRUNCATE TABLE documents;")

    for chunk in chunks:
        vector = get_embedding(chunk)
        cur.execute(
            "INSERT INTO documents (content, embedding) VALUES (%s, %s::vector);",
            (chunk, str(vector)),
        )
        print(f"Inserted chunk: {chunk.splitlines()[0]}")

    conn.commit()
    cur.close()
    conn.close()
    print("Ingestion complete!")


if __name__ == "__main__":
    ingest_markdown("salon_info.md")