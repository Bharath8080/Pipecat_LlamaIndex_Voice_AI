# NovaCart Voice AI Support Assistant 🎙️

A low-latency real-time RAG voice support bot for **NovaCart** built with **Pipecat**, **LlamaIndex**, **ChromaDB**, **FastEmbed**, **Deepgram Flux STT**, **Groq LLM**, and **Cartesia Sonic 3.6 TTS**.

## Performance Benchmarks ⚡

### Pipecat Cloud + Daily (End-to-End)

| Metric | Before *(Tool Calling + AssemblyAI)* | Now *(Direct RAG + Deepgram Flux + Cartesia `sonic-3.6`)* | Change |
| :--- | :--- | :--- | :--- |
| **STT TTFB avg** | `0.509s` | **`0.223s`** *(best: `0.112s`)* | **−56%** |
| **LLM TTFB avg** | `0.100s` *(2 calls + tool wait)* | **`0.100s`** *(1 call only)* | **−1 round-trip** |
| **TTS TTFB avg** | `0.096s` | **`0.131s`** *(best: `0.078s`)* | Similar |
| **Prompt tokens** | `95,357` *(19 turns)* | **`10,420`** *(15 turns)* | **−89% tokens** |
| **Avg sum (STT+LLM+TTS)** | `~0.85 – 1.0s+` | **`~0.45s`** *(best: `~0.28s`)* | **~2× faster** |

### Local Turn Breakdown (`UserBotLatencyObserver`)

- **Before (AssemblyAI + Gradium + unbounded RAG history):** `1.750s`
- **After (Deepgram Flux + Cartesia `sonic-3.6` + lean Direct RAG):** **`1.026s` (−41%)**

## Project Structure

- `bot.py` — Voice pipeline (`run_bot`), `UserBotLatencyObserver`, and runner entrypoint (`bot`, `main`)
- `ingest.py` — Indexes `data/` into local `./chroma_db`
- `novacart_bot/`
  - `config.py` — Environment variables, model names, and `SYSTEM_PROMPT`
  - `rag.py` — ChromaDB + FastEmbed (`BAAI/bge-small-en-v1.5`) retriever & `DirectRAGProcessor`
  - `services.py` — STT, LLM, and TTS service factories
  - `tools.py` — Legacy `search_docs` tool (kept optional for future multi-tool routing)
- `data/` — NovaCart policy documents (returns, refunds, warranty, shipping, support)
- `Dockerfile` & `pcc-deploy.toml` — Pipecat Cloud deployment config

## Quick Start

1. **Install dependencies:**
   ```powershell
   uv sync
   ```
2. **Add your keys in `.env`:**
   ```env
   DEEPGRAM_API_KEY=...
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

## Deploy to Pipecat Cloud

```powershell
pipecat cloud auth login
pipecat cloud secrets set pipecat-rag-secrets --file .env
pipecat cloud deploy
```
