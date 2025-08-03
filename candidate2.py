# ...existing code (less similar to reference.py)...

import os
from typing import Optional
from datetime import datetime, timezone

def store_file(file_content: bytes, filename: str) -> str:
    directory = os.getcwd() + "/uploads_candidate2"
    if not os.path.exists(directory):
        os.makedirs(directory, exist_ok=True)
    filepath = os.path.join(directory, filename)
    with open(filepath, "wb") as f:
        f.write(file_content)
    os.chmod(filepath, 0o644)
    return filepath

async def process_upload(candidate2_file: bytes, file_name: str, title: Optional[str] = None):
    if not file_name:
        raise ValueError("Candidate2: File has no name provided")

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    file_extension = os.path.splitext(file_name)[1].lower()
    new_filename = f"{timestamp}_{file_name}"
    
    saved_path = store_file(candidate2_file, new_filename)
    file_size = os.path.getsize(saved_path)

    if file_size == 0:
        raise ValueError("Candidate2: The saved file is empty or invalid")

    # Just an example return
    return {
        "message": "Candidate2: Upload processed",
        "title": title or file_name,
        "file_path": saved_path,
        "file_type": file_extension[1:],
        "upload_time": timestamp
    }