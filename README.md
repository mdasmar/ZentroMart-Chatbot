# ZentroMart Chatbot

ZentroMart Chatbot is a Streamlit customer-support assistant for a synthetic e-commerce dataset. It combines retrieval-augmented generation (RAG), Azure OpenAI, customer CSV data, and  speech input/output.

The project is an educational prototype. The order lookup and ticket tools are offline simulations and are not production authentication, payment, or customer-support systems.

[Web app](https://zentromart-chatbot.onrender.com/) 

## Features

- Answers policy and help questions from the Markdown knowledge base.
- Uses multilingual sentence-transformer embeddings and a local Chroma vector store.
- Supports order-specific lookup behind verification using either the registered phone suffix or delivery pincode.
- Creates synthetic human-handover tickets in `tools/tickets_created.csv`.
- Supports text chat and microphone-based voice interaction.
- Includes synthetic customers, orders, products, pincodes, holidays, support logs, and practice/evaluation data.

## Environment Varibales

| Variable | Value |
| --- | --- |
| `AZURE_OPENAI_API_KEY` | Key for the Azure OpenAI resource |
| `AZURE_OPENAI_ENDPOINT` | Resource URL such as `https://your-resource.openai.azure.com`. The client appends `/openai/v1/`. |
| `AZURE_OPENAI_DEPLOYMENT_NAME` | Deployment name of a chat model supporting tool calls |
| `GNANI_API_KEY` | Gnani key for speech recognition and synthesis. Without it, local chat runs in text mode. |


## Local setup

Use Python 3.11. From the project root in PowerShell run

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env_example .env }
```

On Linux use `python3.11 -m venv .venv`, `source .venv/bin/activate` and `pip install -r requirements.txt`. Supply the variables above through the shell or a local `.env`. Existing environment variables take priority.

```sh
python build_index.py
python -m streamlit run run.py
```

Open the localhost URL printed by Streamlit. Use a microphone on the browser device. Remote microphone capture requires HTTPS.

## How it works

1. `build_index.py` parses Markdown front matter and sections, downloads a pinned quantized ONNX version of [multilingual MiniLM](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2), and verifies the Chroma section IDs. Rebuild after KB or embedding changes. The new `zentromart_kb_int8` collection is separate from the legacy index. Quantization can change rankings slightly.
2. `src/embeddings.py` runs CPU inference with SentencePiece and mean pooling. `src/retreiver.py` caches the model and Chroma connection and selects up to five sections with maximal marginal relevance.
3. `src/agent.py` uses Azure OpenAI and the existing verification and ticket tools. Streamlit keeps each session's message history separate. For an order, supply the ID and either the last four registered phone digits or the six-digit delivery pincode.
4. `run.py` accepts typed questions and browser recordings. `src/voice.py` uses Gnani STT and TTS with temporary WAV paths unique to each request. Both input modes get spoken replies. Text remains available if synthesis fails.

## Batch-process customer audio

```sh
python batch_audio.py customer_audio_file --output-dir batch_output
```

Place only Gnani-supported audio files in the input directory. Each file produces a transcript, retrieved chunks, text answer and WAV reply. Use distinct input stems so output names stay unique.

## Data and knowledge base

The bundled data is synthetic and includes:

- 300 customers and 1,000 orders.
- 1,783 order-item rows and 70 products.
- 36 pincode/serviceability rows, four warehouse holidays, and 244 support logs.
- 21 Markdown knowledge-base documents covering current policies, FAQs, help articles, agent guidance, marketing content, and one explicitly superseded returns policy.
- Practice files containing 52 questions and 96 conversation rows.

The knowledge-base reference date is 20 October 2026. Current policy documents take precedence over agent guides, help documents, FAQs, and marketing documents; the prompt also handles the explicitly superseded electronics policy.

## Tools

`tools.tools.lookup_order(order_id, verification_value=None)` returns a verification-required response until one valid verification value is supplied. It discloses order data only after verification.

`tools.tools.create_ticket(summary, order_id=None, reason=None, intent=None)` appends a synthetic ticket to `tools/tickets_created.csv`. Summaries must contain at least 20 characters.
