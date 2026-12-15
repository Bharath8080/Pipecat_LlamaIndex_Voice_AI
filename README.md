<p align="left">
  <a href="https://github.com/pipecat-ai/pipecat" target="_blank" rel="noopener noreferrer">
    <img src="https://raw.githubusercontent.com/pipecat-ai/pipecat/main/pipecat.png" alt="Pipecat" height="40" />
  </a>
  &nbsp;&nbsp;
  <a href="https://groq.com" target="_blank" rel="noopener noreferrer">
    <img src="https://console.groq.com/powered-by-groq-dark.svg" alt="Powered by Groq for fast inference." height="32" />
  </a>
</p>

# NovaCart Voice AI Support Assistant 🎙️

A low-latency real-time RAG voice support bot for **NovaCart** built with **Pipecat**, **LlamaIndex**, **ChromaDB**, **FastEmbed**, **AssemblyAI 3.7 Realtime Agent STT**, **Groq LLM (`qwen/qwen3.8-27b`)**, and **Cartesia Sonic 3.6 TTS**.

## Performance Benchmarks ⚡

### Pipecat Cloud + Daily (End-to-End)

| Metric | Before *(Tool Calling + AssemblyAI)* | Now *(Direct RAG + AssemblyAI 3.7 + Qwen3.8-27B + Cartesia `sonic-3.6`)* | Change |
| :--- | :--- | :--- | :--- |
| **STT TTFB avg** | `0.509s` | **`0.358s`** *(best: `0.275s`)* | **−30%** |
| **LLM TTFB avg** | `0.100s` *(2 calls + tool wait)* | **`0.110s`** *(1 call only, best: `0.056s`)* | **−1 round-trip** |
| **TTS TTFB avg** | `0.096s` | **`0.093s`** *(best: `0.065s`)* | **Faster** |
| **Prompt tokens** | `95,357` *(19 turns)* | **`15,115`** *(23 turns)* | **−84% tokens** |
| **Avg sum (STT+LLM+TTS)** | `~0.85 – 1.0s+` | **`~0.56s`** *(best: `~0.40s`)* | **~35–45% faster** |

### Local Turn Breakdown (`UserBotLatencyObserver`)

- **Before (AssemblyAI + Gradium + unbounded RAG history):** `1.750s`
- **After (AssemblyAI 3.7 + `qwen/qwen3.8-27b` + Cartesia `sonic-3.6` + lean Direct RAG):** **`0.959s–1.027s`** *(best turns, −41% to −45%)*

```text
 0.200s  endpointing wait     [config: VAD stop_secs]
 0.347s  transcription        [AssemblyAISTTService#0]
 0.019s  turn detection       [config: user turn strategies]
 0.186s  LLM inference        [GroqLLMService#0]
 0.047s  sentence aggregation [config: text_aggregation_mode]
 0.158s  speech synthesis     [CartesiaTTSService#0]
 0.001s  pipeline             [pipecat]
 0.959s  TOTAL
```

## Pipeline Architecture

```mermaid
flowchart LR
    A["Transport Input<br/>(WebRTC / Daily)"] --> B["AssemblyAI 3.7 STT"]
    B --> C["User Aggregator"]
    C --> D["DirectRAGProcessor<br/>(ChromaDB + FastEmbed)"]
    D --> E["Groq LLM<br/>(qwen/qwen3.8-27b)"]
    E --> F["Cartesia TTS<br/>(sonic-3.6)"]
    F --> G["Transport Output"]
    G --> H["Assistant Aggregator"]
```

<details>
<summary>View Pipecat Frame-Flow Diagram</summary>

<p align="center">
  <img src="assets/pipecat-pipeline.jpg" alt="Pipecat Pipeline Frame Flow" width="320" />
</p>

</details>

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
