# NovaCart Voice AI Support Assistant 🎙️

A real-time RAG voice support bot for **NovaCart** built with **Pipecat**, **LlamaIndex**, **ChromaDB**, **FastEmbed**, **AssemblyAI STT**, **Groq LLM**, and **Cartesia TTS**.

## Performance (Pipecat Cloud + Daily) ⚡

| Metric | Avg Latency |
| :--- | :--- |
| **LLM TTFB** (Groq) | `0.10s` |
| **TTS TTFB** (Cartesia) | `0.096s` |
| **STT TTFB** (AssemblyAI) | `0.509s` |
| **RAG Lookup** (`search_docs`) | `< 1s` |

## Project Structure

- `bot.py` — Voice pipeline (`run_bot`) and runner entrypoint (`bot`, `main`)
- `ingest.py` — Indexes `data/` into local `./chroma_db`
- `novacart_bot/`
  - `config.py` — Environment variables, model names, and `SYSTEM_PROMPT`
  - `rag.py` — ChromaDB + FastEmbed (`BAAI/bge-small-en-v1.5`) retriever
  - `tools.py` — `search_docs` tool for policy & support lookup
  - `services.py` — STT, LLM, and TTS service factories
- `data/` — NovaCart policy documents (returns, refunds, warranty, shipping, support)
- `Dockerfile` & `pcc-deploy.toml` — Pipecat Cloud deployment config

## Quick Start

1. **Install dependencies:**
   ```powershell
   uv sync
   ```
2. **Add your keys in `.env`:**
   ```env
   ASSEMBLYAI_API_KEY=...
   GROQ_API_KEY=...
   CARTESIA_API_KEY=...
   ```
3. **Ingest documents:**
   ```powershell
   uv run python ingest.py
   ```
4. **Run the voice bot locally:**
   ```powershell
   uv run python bot.py
   ```
   Open `http://localhost:7860/client` in your browser.
5. *(Optional)* **Monitor live turns in a second terminal:**
   ```powershell
   pipecat tail
   ```

## Deploy to Pipecat Cloud

```powershell
pipecat cloud auth login
pipecat cloud secrets set pipecat-rag-secrets --file .env
pipecat cloud deploy
```
