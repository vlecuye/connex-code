# Transcript Analysis Pipeline

A high-precision tool for analyzing banking conversation transcripts using Gemini 3.5 Flash. It identifies the primary intent, tracks how topics evolve turn-by-turn, and provides evidence-based rationales for every decision.

## 🚀 Quick Start

### 1. Prerequisites
- Google Cloud Project with Vertex AI enabled.
- Python 3.10+ installed.
- `uv` installed (recommended): `curl -LsSf https://astral.sh/uv/install.sh | sh`

### 2. Setup
Install the required dependencies:
```bash
# Using uv (Recommended)
uv sync

# OR using standard pip
pip install -r requirements.txt
```

### 3. Configuration
The pipeline is controlled via environment variables. You can create a `.env` file in this directory:
```bash
INPUT_BUCKET=your-transcript-bucket
INPUT_PREFIX=path/to/transcripts/
OUTPUT_BUCKET=your-results-bucket (optional)
GEMINI_MODEL=gemini-3.5-flash
```

### 4. Running the Pipeline
Simply run the batch processor:
```bash
uv run python batch_process.py
```

---

## 📂 Project Structure

- `analyzer.py`: The core extraction logic. Handles the LLM interaction and taxonomy matching.
- `batch_process.py`: The automation script. Scans GCS buckets, runs the analysis, and saves results.
- `topics.json`: The banking taxonomy containing 549+ unique topics.
- `results/`: Local folder where JSON analysis results are stored.

---

## 📊 Understanding the Output

Each analysis result is a JSON file containing:
- **`primary_topic`**: The main reason the customer called (Root Intent).
- **`initial_topic`**: How the conversation started.
- **`topic_evolution`**: A turn-by-turn map of how the discussion shifted or became more specific.
- **`evidence_based_rationale`**: Direct quotes from the transcript that prove why the model chose those topics.
- **`confusing_topics`**: Other topics that were considered (with a likelihood > 0.5), helping identify areas of ambiguity.
- **`story`**: A concise narrative summary of the call.

---

## 🛠 Advanced Usage

### Custom Taxonomy
If you want to use a different topic list, point to it using:
`export TAXONOMY_PATH=your_new_topics.json`

### Change Region
To run the model in a specific region (default is `global`):
`export GOOGLE_CLOUD_LOCATION=us-central1`
