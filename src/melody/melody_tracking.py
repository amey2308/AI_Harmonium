
import time


class MelodyTracker:
    def __init__(self, stable_frames=3, silence_timeout=0.30):
        self.stable_frames = stable_frames
        self.silence_timeout = silence_timeout

        self.candidate_key = None
        self.candidate_count = 0
        self.candidate_start = None

        self.current_note = None
        self.current_key = None
        self.note_start = None
        self.last_valid_time = None

        self.melody = []

    def _get_key(self, swara_data):
        if not isinstance(swara_data, dict):
            return None

        swara = swara_data.get("swara")
        octave = swara_data.get("octave")

        if swara is None or octave is None:
            return None

        return swara, octave

    def _finish_current_note(self, end_time):
        if self.current_note is None:
            return None

        duration = max(0.0, end_time - self.note_start)

        event = {
            "swara": self.current_note["swara"],
            "octave": self.current_note["octave"],
            "frequency": self.current_note.get("frequency"),
            "start_time": round(self.note_start, 3),
            "end_time": round(end_time, 3),
            "duration": round(duration, 3)
        }

        self.melody.append(event)

        self.current_note = None
        self.current_key = None
        self.note_start = None
        self.last_valid_time = None

        return event

    def add_swara(self, swara_data, timestamp=None):
        if timestamp is None:
            timestamp = time.monotonic()

        # No valid pitch detected
        key = self._get_key(swara_data)

        if key is None:
            self.candidate_key = None
            self.candidate_count = 0
            self.candidate_start = None
            return self.check_silence(timestamp)

        # Same note is continuing
        if key == self.current_key:
            self.last_valid_time = timestamp
            self.candidate_key = None
            self.candidate_count = 0
            self.candidate_start = None
            return None

        # A new candidate note has appeared
        if key != self.candidate_key:
            self.candidate_key = key
            self.candidate_count = 1
            self.candidate_start = timestamp
        else:
            self.candidate_count += 1

        # Wait until the new note is stable
        if self.candidate_count < self.stable_frames:
            return None

        completed_event = None

        # Finish the previous note at the new note's
        # first candidate timestamp
        if self.current_note is not None:
            completed_event = self._finish_current_note(
                self.candidate_start
            )

        # Start tracking the new note
        self.current_note = {
            "swara": swara_data["swara"],
            "octave": swara_data["octave"],
            "frequency": swara_data.get("frequency")
        }

        self.current_key = key
        self.note_start = self.candidate_start
        self.last_valid_time = timestamp

        self.candidate_key = None
        self.candidate_count = 0
        self.candidate_start = None

        return completed_event

    def check_silence(self, timestamp=None):
        if timestamp is None:
            timestamp = time.monotonic()

        if self.current_note is None:
            return None

        silence_duration = timestamp - self.last_valid_time

        if silence_duration >= self.silence_timeout:
            return self._finish_current_note(self.last_valid_time)

        return None

    def finish(self, timestamp=None):
        if timestamp is None:
            timestamp = time.monotonic()

        if self.current_note is None:
            return None

        return self._finish_current_note(timestamp)

    def get_melody(self):
        return list(self.melody)

    def reset(self):
        self.candidate_key = None
        self.candidate_count = 0
        self.candidate_start = None

        self.current_note = None
        self.current_key = None
        self.note_start = None
        self.last_valid_time = None

        self.melody.clear()
