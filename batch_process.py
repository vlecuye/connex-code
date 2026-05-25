import os
import json
import asyncio
from google.cloud import storage
from analyzer import TranscriptAnalyzer

# Pipeline Configuration
INPUT_BUCKET = os.getenv("INPUT_BUCKET", "all-in-demo-transcripts")
INPUT_PREFIX = os.getenv("INPUT_PREFIX", "test-input/")
OUTPUT_BUCKET = os.getenv("OUTPUT_BUCKET", None) # If None, saves only locally
LOCAL_OUTPUT_DIR = os.getenv("LOCAL_OUTPUT_DIR", "results")

async def batch_process():
    # Initialize GCS client
    storage_client = storage.Client()
    input_bucket = storage_client.bucket(INPUT_BUCKET)
    
    # Initialize analyzer
    analyzer = TranscriptAnalyzer()
    
    # Ensure local output directory exists
    local_dir = f"transcript-analyzer/{LOCAL_OUTPUT_DIR}"
    os.makedirs(local_dir, exist_ok=True)
    
    print(f"--- Pipeline Started ---")
    print(f"Input: gs://{INPUT_BUCKET}/{INPUT_PREFIX}")
    print(f"Local Output: {local_dir}")
    if OUTPUT_BUCKET:
        print(f"GCS Output: gs://{OUTPUT_BUCKET}/")
    
    # List all files in the prefix (Full Scan)
    blobs = input_bucket.list_blobs(prefix=INPUT_PREFIX)
    
    count = 0
    for blob in blobs:
        # Process only .txt files
        if not blob.name.lower().endswith(".txt"):
            continue
            
        print(f"\n[{count+1}] Processing: {blob.name}")
        
        try:
            # Read transcript from GCS
            transcript_text = blob.download_as_text()
            
            # Analyze
            result = await analyzer.analyze(transcript_text)
            
            # Save locally
            filename = os.path.basename(blob.name).replace(".txt", ".json")
            local_path = f"{local_dir}/{filename}"
            with open(local_path, "w") as f:
                json.dump(result, f, indent=2)
            
            # Upload to GCS if output bucket is configured
            if OUTPUT_BUCKET:
                output_bucket = storage_client.bucket(OUTPUT_BUCKET)
                output_blob_name = blob.name.replace(".txt", ".json")
                output_blob = output_bucket.blob(output_blob_name)
                output_blob.upload_from_string(json.dumps(result, indent=2), content_type="application/json")
                print(f"Uploaded to gs://{OUTPUT_BUCKET}/{output_blob_name}")

            print(f"Success: {result['primary_topic']}")
            count += 1
            
        except Exception as e:
            print(f"Error processing {blob.name}: {e}")

    print(f"\n--- Pipeline Complete. Processed {count} files. ---")

if __name__ == "__main__":
    asyncio.run(batch_process())
