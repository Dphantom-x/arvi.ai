"""
Asynchronous Ingestion Pipeline — Firestore Upload Script
Reads lorebook.json (the pre-computed Metadata Track) and uploads each
timed cue as a document to the `media_metadata` Firestore collection.

Usage:
    pip install google-cloud-firestore
    export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account.json"
    python upload_to_firestore.py
"""

import json
import os
import sys

from google.cloud import firestore


LOREBOOK_PATH = os.path.join(
    os.path.dirname(__file__), "..", "frontend", "src", "lorebook.json"
)
COLLECTION_NAME = "media_metadata"


def load_lorebook(path: str) -> list:
    print(f"\U0001f4c2 [Ingest]: Reading lorebook from {os.path.abspath(path)}")
    with open(path, "r", encoding="utf-8") as f:
        entries = json.load(f)
    print(f"\U0001f4c2 [Ingest]: Loaded {len(entries)} cue entries")
    return entries


def upload_entries(entries: list):
    print("\u2601\ufe0f  [Firestore]: Initializing Firestore client...")
    db = firestore.Client()
    collection_ref = db.collection(COLLECTION_NAME)

    for i, entry in enumerate(entries, start=1):
        doc_id = f"cue_{entry['start']}"
        doc_data = {
            "start": entry["start"],
            "end": entry["end"],
            "ai_context": entry.get("ai_context", ""),
            "subtitle_text": entry.get("subtitle_text", ""),
            "audio_src": entry.get("audio_src", ""),
        }

        print(
            f"\u2601\ufe0f  [Firestore]: Uploading cue {i}/{len(entries)} "
            f"(t={entry['start']}s\u2013{entry['end']}s) \u2192 {COLLECTION_NAME}/{doc_id}"
        )
        collection_ref.document(doc_id).set(doc_data)
        print(f"\u2705 [Firestore]: {doc_id} written successfully")

    print(
        f"\n\U0001f680 [Ingest Complete]: {len(entries)} documents uploaded to "
        f"'{COLLECTION_NAME}' collection"
    )


def main():
    if not os.path.exists(LOREBOOK_PATH):
        print(f"\u274c [Error]: Lorebook not found at {LOREBOOK_PATH}")
        sys.exit(1)

    entries = load_lorebook(LOREBOOK_PATH)
    upload_entries(entries)


if __name__ == "__main__":
    main()
