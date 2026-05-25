import os
import json
import asyncio
from google import genai
from google.genai import types
import google.auth

# Environment configuration for auth and model access
os.environ["GOOGLE_API_USE_MTLS"] = "never"
os.environ["GOOGLE_API_USE_CLIENT_CERTIFICATE"] = "false"

# Model Configuration from Environment
DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")
DEFAULT_LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION", "global")

class TranscriptAnalyzer:
    def __init__(self, model_id=DEFAULT_MODEL, location=DEFAULT_LOCATION):
        _, self.project_id = google.auth.default()
        self.client = genai.Client(
            vertexai=True,
            project=self.project_id,
            location=location
        )
        self.model_id = model_id
        self.taxonomy = self._load_taxonomy()

    def _load_taxonomy(self):
        taxonomy_path = os.getenv("TAXONOMY_PATH", "topics.json")
        if not os.path.exists(taxonomy_path):
             # Fallback for local dev if not in the same dir
             taxonomy_path = os.path.join(os.path.dirname(__file__), "topics.json")
        with open(taxonomy_path, "r") as f:
            return json.load(f)

    def _get_system_instruction(self):
        return f"""You are a specialized conversational analyst for a major financial institution.
Your task is to analyze transcripts and classify them using the following taxonomy of {len(self.taxonomy)} topics.

### TAXONOMY:
{json.dumps(self.taxonomy, indent=2)}

### TASKS:
1. Identify the 'primary_topic': This is the MAIN INTENT or ROOT REASON for the customer's call. Even if the topic shifts later, the primary topic should reflect why the customer contacted the bank.
2. Identify the 'initial_topic': This is the topic as it first appears at the beginning of the conversation.
3. Track the 'topic_evolution': Record every refinement or shift. This MUST include the hierarchical progression (e.g., if the user starts with a general problem and later clarifies specific details, record both the turn and the new topic).
4. Summarize the 'story' (narrative flow) of the whole conversation.
5. Provide an 'evidence_based_rationale' explaining the classification path. Include direct quotes for each step in the evolution.
6. Identify any 'confusing_topics' where 'confusion_likelihood' is GREATER than 0.5. 
   - **CONSTRAINT**: Do NOT include broader parent categories of the selected topics (e.g., if you selected a specific 'Credit Card' sub-topic, do not list the general 'Credit Card' category as confusing). Only list distinct alternatives.

### CONSTRAINTS:
- Use EXACT 'display_name' values from the taxonomy.
- Conversational turns are determined by each speaker change (e.g., 'Customer:' and 'Agent:' lines).
- Be precise with turn numbers for each refinement in the evolution.
"""

    async def analyze(self, transcript_text):
        response_schema = {
            "type": "OBJECT",
            "properties": {
                "primary_topic": {"type": "STRING"},
                "initial_topic": {"type": "STRING"},
                "story": {"type": "STRING"},
                "topic_evolution": {
                    "type": "ARRAY",
                    "items": {
                        "type": "OBJECT",
                        "properties": {
                            "turn": {"type": "INTEGER"},
                            "topic": {"type": "STRING"}
                        },
                        "required": ["turn", "topic"]
                    }
                },
                "evidence_based_rationale": {"type": "STRING"},
                "confusing_topics": {
                    "type": "ARRAY",
                    "items": {
                        "type": "OBJECT",
                        "properties": {
                            "topic": {"type": "STRING"},
                            "reason": {"type": "STRING"},
                            "confusion_likelihood": {"type": "NUMBER"}
                        },
                        "required": ["topic", "reason", "confusion_likelihood"]
                    }
                }
            },
            "required": ["primary_topic", "initial_topic", "story", "topic_evolution", "evidence_based_rationale", "confusing_topics"]
        }

        config = types.GenerateContentConfig(
            system_instruction=self._get_system_instruction(),
            response_mime_type="application/json",
            response_schema=response_schema,
            temperature=0.1,
        )

        response = await self.client.aio.models.generate_content(
            model=self.model_id,
            contents=transcript_text,
            config=config
        )

        return response.parsed

# For local direct testing
if __name__ == "__main__":
    async def run_test():
        analyzer = TranscriptAnalyzer()
        print(f"Initialized with model: {analyzer.model_id}")
    asyncio.run(run_test())
