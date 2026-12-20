# Running Structured Extraction Pipeline

From the project root:

```bash
cd /Users/meera/Documents/MyVault/projects/StructuredExtractionPipeline
```

## Run the full app locally

The application uses Ollama and the `llama3.2:3b` model. Run three processes in separate terminals.

### Terminal 1: Ollama

```bash
ollama serve
```

Skip this if Ollama is already running. The model must be available:

```bash
ollama pull llama3.2:3b
ollama list
```

### Terminal 2: API

```bash
cd /Users/meera/Documents/MyVault/projects/StructuredExtractionPipeline
.venv/bin/python -m uvicorn api:app --reload --port 8000
```

Check the API at http://localhost:8000.

### Terminal 3: React UI

```bash
cd /Users/meera/Documents/MyVault/projects/StructuredExtractionPipeline/frontend
npm run dev
```

Open the URL printed by Vite, usually http://localhost:5173.

## Run tests

```bash
cd /Users/meera/Documents/MyVault/projects/StructuredExtractionPipeline
.venv/bin/python -m pytest -p no:cacheprovider nonapi/test_extractor.py -v
```

## Run the non-UI demo

With Ollama running:

```bash
cd /Users/meera/Documents/MyVault/projects/StructuredExtractionPipeline
.venv/bin/python -m nonapi.demo
```

## Run the labeled evaluation

With Ollama running:

```bash
cd /Users/meera/Documents/MyVault/projects/StructuredExtractionPipeline
.venv/bin/python -m nonapi.eval
```

The evaluation compares prompt-only and structured Ollama extraction.
