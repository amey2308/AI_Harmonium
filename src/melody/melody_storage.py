
import json
from pathlib import Path
from datetime import datetime, timezone


class MelodyStorage:

    def __init__(self, file_path=None):

        if file_path is None:
            project_root = Path(__file__).resolve().parents[2]

            file_path = (
                project_root
                / "database"
                / "singers"
                / "melody_history.json"
            )

        self.file_path = Path(file_path)

    def _load_history(self):

        if not self.file_path.exists():
            return []

        with open(self.file_path, "r", encoding="utf-8") as file:
            history = json.load(file)

        if not isinstance(history, list):
            raise ValueError("Invalid melody history format.")

        return history

    def save_melody(self, melody, melody_name="Untitled Melody"):

        if not isinstance(melody, list) or not melody:
            raise ValueError("Melody must be a non-empty list.")

        required_fields = [
            "swara",
            "octave",
            "start_time",
            "end_time",
            "duration"
        ]

        for note in melody:

            if not isinstance(note, dict):
                raise ValueError("Invalid note format.")

            for field in required_fields:
                if field not in note:
                    raise ValueError(f"Missing field: {field}")

        history = self._load_history()

        melody_record = {
            "melody_id": max(
                (item.get("melody_id", 0) for item in history),
                default=0
            ) + 1,

            "melody_name": melody_name,

            "created_at": datetime.now(
                timezone.utc
            ).isoformat(),

            "total_notes": len(melody),

            "notes": melody
        }

        history.append(melody_record)

        self.file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        temp_path = self.file_path.with_suffix(".tmp")

        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(history, file, indent=4)

        temp_path.replace(self.file_path)

        return melody_record

    def get_all_melodies(self):

        return self._load_history()

    def get_melody_by_id(self, melody_id):

        history = self._load_history()

        for record in history:

            if record.get("melody_id") == melody_id:
                return record

        return None
