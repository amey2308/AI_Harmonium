
import json
from pathlib import Path
from datetime import datetime


def save_melody(melody, filename=None):

    project_root = Path(__file__).resolve().parents[2]

    recordings_folder = project_root / "recordings"
    recordings_folder.mkdir(parents=True, exist_ok=True)

    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"melody_{timestamp}.json"

    file_path = recordings_folder / filename

    melody_data = {
        "project": "MelodyMate AI",
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "total_notes": len(melody),
        "melody": melody
    }

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(
            melody_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nMelody successfully saved!")
    print("File:", file_path)

    return file_path


def load_melody(filename):

    project_root = Path(__file__).resolve().parents[2]

    file_path = project_root / "recordings" / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)
