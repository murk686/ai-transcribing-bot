from huggingface_hub import snapshot_download
import os

print("Starting download of google/flan-t5-base (this may take a while)...")
print("It will resume automatically if interrupted.")

try:
    local_path = snapshot_download(
        repo_id="google/flan-t5-base",
        cache_dir="./hf_cache",           # Saves in your project folder
        resume_download=True,             # This enables resume
        allow_patterns=["*.safetensors", "config.json", "tokenizer*"],  # Only essential files
        max_workers=4                     # Lower number = more stable on slow connection
    )
    print(f"\n✅ Download completed successfully!")
    print(f"Model saved at: {local_path}")
    
except Exception as e:
    print(f"\n❌ Error during download: {e}")
    print("You can run this script again — it should resume from where it left off.")