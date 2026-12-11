
import time
import queue

import numpy as np
import sounddevice as sd

from src.audio import microphone
from src.pitch.pitch_detection import detect_pitch
from src.pitch.sa_detection import AutomaticSaDetector
from src.music.swara_mapping import SwaraMapper
from src.melody.melody_tracking import MelodyTracker
from src.melody.melody_storage import MelodyStorage
from src.harmonium.harmonium_controller import HarmoniumController


SAMPLE_RATE = microphone.SAMPLE_RATE
BLOCK_SIZE = microphone.BLOCK_SIZE

FRAME_LENGTH = 4096

CALIBRATION_TIMEOUT = 30

MIN_VOICE_RMS = 0.0005

SILENCE_RELEASE_SECONDS = 0.25

STABLE_NOTE_FRAMES = 3


class LiveAudioBuffer:

    def __init__(self, frame_length=FRAME_LENGTH):

        self.frame_length = frame_length

        self.audio = np.array(
            [],
            dtype=np.float32
        )

    def add(self, audio_data):

        chunk = np.asarray(
            audio_data,
            dtype=np.float32
        ).flatten()

        self.audio = np.concatenate(
            (self.audio, chunk)
        )

        if len(self.audio) > self.frame_length:

            self.audio = self.audio[
                -self.frame_length:
            ]

    def get_latest(self):

        if len(self.audio) < self.frame_length:
            return None

        return self.audio.copy()

    def clear(self):

        self.audio = np.array(
            [],
            dtype=np.float32
        )


class NoteStabilizer:

    def __init__(
        self,
        stable_frames=STABLE_NOTE_FRAMES,
        silence_release=SILENCE_RELEASE_SECONDS
    ):

        self.stable_frames = stable_frames
        self.silence_release = silence_release

        self.candidate = None
        self.candidate_count = 0

        self.current = None
        self.last_voiced_time = None

    def update(self, swara_data, now=None):

        if now is None:
            now = time.monotonic()

        if swara_data is None:

            self.candidate = None
            self.candidate_count = 0

            if self.last_voiced_time is None:
                return self.current

            if (
                now - self.last_voiced_time
                >= self.silence_release
            ):

                self.current = None
                self.last_voiced_time = None

                return None

            return self.current

        key = (
            swara_data["swara"],
            int(swara_data["octave"]),
            int(swara_data["semitones_from_sa"])
        )

        self.last_voiced_time = now

        if key == self.current:

            self.candidate = None
            self.candidate_count = 0

            return self.current

        if key == self.candidate:

            self.candidate_count += 1

        else:

            self.candidate = key
            self.candidate_count = 1

        if self.candidate_count >= self.stable_frames:

            self.current = self.candidate

            self.candidate = None
            self.candidate_count = 0

        return self.current

    def reset(self):

        self.candidate = None
        self.candidate_count = 0

        self.current = None
        self.last_voiced_time = None


def audio_rms(audio):

    audio = np.asarray(
        audio,
        dtype=np.float32
    ).flatten()

    if len(audio) == 0:
        return 0.0

    return float(
        np.sqrt(
            np.mean(
                np.square(audio, dtype=np.float64)
            )
        )
    )


def clear_audio_queue():

    while True:

        try:
            microphone.audio_queue.get_nowait()

        except queue.Empty:
            break


def main():

    print("\n====================================")
    print("          MELODYMATE AI")
    print("    LIVE HARMONIUM PARTNER")
    print("====================================")

    audio_buffer = LiveAudioBuffer()

    sa_detector = AutomaticSaDetector()

    tracker = MelodyTracker(
        stable_frames=STABLE_NOTE_FRAMES,
        silence_timeout=SILENCE_RELEASE_SECONDS
    )

    storage = MelodyStorage()

    harmonium_controller = None

    clear_audio_queue()

    try:

        print("\nOpening microphone...")

        with sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=microphone.CHANNELS,
            blocksize=BLOCK_SIZE,
            dtype="float32",
            callback=microphone.audio_callback
        ):

            # ---------------- SA CALIBRATION ----------------

            print("\nSTEP 1: SA CALIBRATION")

            print(
                "Sing and hold ONLY your chosen Sa steadily."
            )

            print(
                "Do not sing a melody during calibration.\n"
            )

            calibration_start = time.monotonic()

            sa_result = None

            while (
                time.monotonic() - calibration_start
                < CALIBRATION_TIMEOUT
            ):

                try:

                    chunk = microphone.audio_queue.get(
                        timeout=0.2
                    )

                except queue.Empty:
                    continue

                audio_buffer.add(chunk)

                frame = audio_buffer.get_latest()

                if frame is None:
                    continue

                if audio_rms(frame) < MIN_VOICE_RMS:
                    continue

                frequency = detect_pitch(frame)

                if frequency is not None:
                    sa_detector.add_pitch(frequency)

                sa_result = sa_detector.detect_sa()

                if sa_result is not None:
                    break

            if sa_result is None:

                raise TimeoutError(
                    "Could not calibrate Sa. "
                    "Sing one steady note and try again."
                )

            sa_frequency = sa_result["sa_frequency"]

            mapper = SwaraMapper(sa_frequency)

            sa_midi_note = round(
                69 + 12 * np.log2(sa_frequency / 440.0)
            )

            print("\nSa calibration successful.")

            print(
                f"Sa frequency: {sa_frequency:.2f} Hz"
            )

            print(
                f"Sa MIDI note: {sa_midi_note}"
            )

            print(
                f"Calibration retained readings: "
                f"{sa_result['confidence']}%"
            )

            # ---------------- HARMONIUM ----------------

            print("\nSTEP 2: HARMONIUM INITIALIZATION")

            harmonium_controller = HarmoniumController(
                sa_midi_note=sa_midi_note
            )

            print("Harmonium ready.")

            audio_buffer.clear()

            clear_audio_queue()

            # ---------------- LIVE MELODY ----------------

            print("\nSTEP 3: LIVE MELODY")

            print(
                "Sing one note at a time. Press Ctrl+C to stop."
            )

            stabilizer = NoteStabilizer()

            last_displayed = None

            while True:

                try:

                    chunk = microphone.audio_queue.get(
                        timeout=0.1
                    )

                except queue.Empty:

                    stable_key = stabilizer.update(None)

                    if stable_key is None:
                        harmonium_controller.stop()

                    continue

                audio_buffer.add(chunk)

                frame = audio_buffer.get_latest()

                if frame is None:
                    continue

                now = time.monotonic()

                rms = audio_rms(frame)

                # Silence / background noise check
                if rms < MIN_VOICE_RMS:

                    tracker.add_swara(
                        None,
                        timestamp=now
                    )

                    stable_key = stabilizer.update(
                        None,
                        now
                    )

                    if stable_key is None:
                        harmonium_controller.stop()

                    continue

                # Pitch detection
                frequency = detect_pitch(frame)

                if frequency is None:

                    tracker.add_swara(
                        None,
                        timestamp=now
                    )

                    stable_key = stabilizer.update(
                        None,
                        now
                    )

                    if stable_key is None:
                        harmonium_controller.stop()

                    continue

                # Convert frequency to Indian Swara
                swara_data = mapper.frequency_to_swara(
                    frequency
                )

                if swara_data is None:

                    stable_key = stabilizer.update(
                        None,
                        now
                    )

                    tracker.add_swara(
                        None,
                        timestamp=now
                    )

                    if stable_key is None:
                        harmonium_controller.stop()

                    continue

                # Confirm note stability
                stable_key = stabilizer.update(
                    swara_data,
                    now
                )

                if stable_key is not None:

                    stable_data = {
                        "swara": stable_key[0],
                        "octave": stable_key[1],
                        "semitones_from_sa": stable_key[2],
                        "frequency": frequency
                    }

                    tracker.add_swara(
                        stable_data,
                        timestamp=now
                    )

                    harmonium_controller.play_swara(
                        stable_data
                    )

                    if stable_key != last_displayed:

                        print(
                            f"Playing: {stable_key[0]} | "
                            f"Octave: {stable_key[1]} | "
                            f"Pitch: {frequency:.1f} Hz"
                        )

                        last_displayed = stable_key

                else:

                    tracker.add_swara(
                        None,
                        timestamp=now
                    )

    except KeyboardInterrupt:

        print("\n\nRecording stopped by user.")

    except Exception as error:

        print("\nMELODYMATE AI ERROR:", error)

    finally:

        if harmonium_controller is not None:

            print("\nStopping harmonium...")

            try:
                harmonium_controller.close()

            except Exception as error:
                print("Harmonium shutdown error:", error)

        final_note = tracker.finish()

        if final_note is not None:
            print("Completed final note:", final_note.get("swara"))

        melody = tracker.get_melody()

        print("\n====================================")
        print("          MELODY SUMMARY")
        print("====================================")

        print(
            "Total detected notes:",
            len(melody)
        )

        if melody:

            print("\nDetected Sargam sequence:")

            print(
                " -> ".join(
                    note["swara"]
                    for note in melody
                )
            )

            try:

                record = storage.save_melody(
                    melody,
                    melody_name="Live Harmonium Melody"
                )

                print("\nMelody saved successfully!")

                print(
                    "Melody ID:",
                    record["melody_id"]
                )

                print(
                    "File:",
                    storage.file_path
                )

            except Exception as error:

                print(
                    "Melody storage error:",
                    error
                )

        else:

            print(
                "\nNo melody detected. Nothing was saved."
            )

        print("\n====================================")
        print("MELODYMATE AI SESSION COMPLETED")
        print("====================================")


if __name__ == "__main__":
    main()
