# Nail Salon RAG Chatbot

A lightweight **Retrieval-Augmented Generation (RAG)** terminal chatbot for **Luxe Nails Salon**, built with **Python**, **Google Gemini (`google-genai`)**, and **PostgreSQL (`pgvector`)**.

The chatbot acts as a friendly virtual receptionist that answers customer FAQs and checks open appointment slots using grounded salon data.

---

## How It Works

This app combines **unstructured vector search** and **structured SQL queries** before generating each reply:

1. **Database Setup (`init.sql`)**: Initializes PostgreSQL with the `pgvector` extension, creating:
   - `documents`: stores FAQ text chunks alongside 768-dimensional vector embeddings.
   - `appointments`: stores stylist schedules and booking availability, pre-seeded with sample slots.
2. **Knowledge Ingestion (`ingest.py`)**: Reads `salon_info.md` (hours, location, pricing, cancellation policy), splits it by Markdown headings (`##`), generates embeddings with `gemini-embedding-001`, and saves them into `documents`.
3. **Hybrid Retrieval & Chat (`chatbot.py`)**: For every user message, the bot:
   - Embeds the question and retrieves the top matching FAQ sections from `documents` using cosine distance (`<=>`).
   - Queries unbooked time slots from `appointments` via SQL.
   - Sends both contexts to `gemini-3.5-flash` to answer questions accurately and guide customers through simulated appointment bookings.

---

## Project Structure

```text
nail-salon-rag/
├── chatbot.py           # Interactive CLI receptionist chatbot (RAG + SQL)
├── ingest.py            # Chunks and embeds salon_info.md into pgvector
├── salon_info.md        # Salon FAQ knowledge base (hours, services, policies)
├── init.sql             # Database schema & sample appointment seed data
├── docker-compose.yml   # Orchestrates PostgreSQL (pgvector) and Python app
├── Dockerfile           # Python 3.11 container image
├── requirements.txt     # Python dependencies
└── .env.example         # Template for environment variables
```

---

## Quick Start (Docker Compose)

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (with Docker Compose)
- A [Google Gemini API Key](https://aistudio.google.com/apikey)

### 1. Configure Environment Variables
Copy the example environment file and add your Gemini API key:

```bash
cp .env.example .env
```

Open `.env` and set your key:

```env
GEMINI_API_KEY=your_actual_api_key_here
DATABASE_URL=postgresql://salon_user:salon_pass@db:5432/salon_db
```

### 2. Start the Services
Build and start the PostgreSQL (`pgvector`) database and Python container:

```bash
docker compose up -d --build
```

### 3. Ingest Salon Knowledge Base
Embed and load `salon_info.md` into the `documents` vector table:

```bash
docker compose exec app python ingest.py
```

### 4. Start the Chatbot
Launch the interactive CLI receptionist:

```bash
docker compose exec app python chatbot.py
```

Type `quit` or `exit` at any time to end the chat session.

---

## Running Python Locally (Without App Container)

If you prefer running Python directly on your host machine while keeping PostgreSQL in Docker:

1. Start only the database container:
   ```bash
   docker compose up -d db
   ```
2. Update `DATABASE_URL` in `.env` to use `localhost` instead of `db`:
   ```env
   DATABASE_URL=postgresql://salon_user:salon_pass@localhost:5432/salon_db
   ```
3. Install dependencies and run:
   ```bash
   pip install -r requirements.txt
   python ingest.py
   python chatbot.py
   ```
