
from pathlib import Path
import json

PROJECT_ROOT = Path(__file__).resolve().parent.parent

FOLDERS = [
    "config",
    "assets/characters",
    "videos",
    "videos/renders",
    "videos/final",
]

def prepare_project():
    for folder in FOLDERS:
        (PROJECT_ROOT / folder).mkdir(parents=True, exist_ok=True)

    status = {
        "project": "Stickman YouTube Automation",
        "status": "initialized",
        "video_generation": "not configured yet",
        "cloud_renderer": "not connected yet",
        "youtube_upload": "not configured yet",
    }

    status_file = PROJECT_ROOT / "config" / "status.json"
    status_file.parent.mkdir(parents=True, exist_ok=True)
    status_file.write_text(
        json.dumps(status, indent=2),
        encoding="utf-8"
    )

    print("Project folders created successfully.")
    print("Next step: configure the cloud renderer.")

if __name__ == "__main__":
    prepare_project()
