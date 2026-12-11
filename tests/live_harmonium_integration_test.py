
import sys
import time
import numpy as np
import sounddevice as sd
from pathlib import Path

# ==========================================
# ADD PROJECT ROOT TO PYTHON PATH
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

# Import project modules after setting path
from src.pitch.pitch_detection import detect_pitch
from src.pitch.sa_detection import AutomaticSaDetector
from src.music.swara_mapping import SwaraMapper
from src.melody.melody_tracking import MelodyTracker
from src.melody.melody_sequence import save_melody
from src.harmonium.harmonium_controller import HarmoniumController


# ==========================================
# AUDIO SETTINGS
# ==========================================

SAMPLE_RATE = 44100
BLOCK_SIZE = 8192
RMS_THRESHOLD = 0.003
CALIBRATION_TIME = 10


# ==========================================
# MAIN FUNCTION
# ==========================================

def main():

    sa_detector = AutomaticSaDetector()

    tracker = None
    controller = None

    print("\n======================================")
    print("       MELODY MATE AI")
    print("       LIVE INTEGRATION")
    print("======================================")

    print("\nSTEP 1: SA CALIBRATION")
    print("Sing your chosen Sa continuously for 10 seconds.")
    print("Keep your microphone close enough to capture your voice.")

    try:

        with sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            blocksize=BLOCK_SIZE,
            dtype="float32"
        ) as stream:

            # ==========================================
            # SA CALIBRATION
            # ==========================================

            start_time = time.monotonic()

            while time.monotonic() - start_time < CALIBRATION_TIME:

                audio_data, overflowed = stream.read(BLOCK_SIZE)

                audio = audio_data.flatten()

                rms = np.sqrt(np.mean(audio ** 2))

                if rms < RMS_THRESHOLD:
                    print("Waiting for Sa...")
                    continue

                pitch = detect_pitch(audio)

                if pitch is not None:

                    sa_detector.add_pitch(pitch)

                    print(f"Calibration pitch: {pitch:.2f} Hz")

            # ==========================================
            # DETECT SA
            # ==========================================

            sa_result = sa_detector.detect_sa()

            if sa_result is None:

                print("\nSa calibration failed. Try again.")
                return

            sa_frequency = sa_result["sa_frequency"]
            sa_midi = sa_result["midi_note"]

            print("\nSa Calibration Completed!")
            print("Sa Frequency:", sa_frequency, "Hz")
            print("Sa MIDI Note:", sa_midi)
            print("Calibration Confidence:", sa_result["confidence"], "%")

            # ==========================================
            # INITIALIZE MUSIC MODULES
            # ==========================================

            mapper = SwaraMapper(sa_frequency)

            tracker = MelodyTracker(stable_frames=3)

            controller = HarmoniumController(sa_midi)

            print("\nSTEP 2: LIVE HARMONIUM PLAYBACK")
            print("Sing different notes.")
            print("Use headphones to avoid audio feedback.")
            print("Press Ctrl + C to stop.")

            silence_count = 0

            # ==========================================
            # LIVE SINGING AND MELODY TRACKING
            # ==========================================

            while True:

                audio_data, overflowed = stream.read(BLOCK_SIZE)

                audio = audio_data.flatten()

                rms = np.sqrt(np.mean(audio ** 2))

                # --------------------------------------
                # SILENCE DETECTION
                # --------------------------------------

                if rms < RMS_THRESHOLD:

                    silence_count += 1

                    if silence_count == 3:

                        tracker.end_note()

                        controller.stop()

                        print("\nSilence detected. Note stopped.")

                    continue

                silence_count = 0

                # --------------------------------------
                # PITCH DETECTION
                # --------------------------------------

                pitch = detect_pitch(audio)

                if pitch is None:
                    continue

                # --------------------------------------
                # SWARA DETECTION
                # --------------------------------------

                swara_result = mapper.frequency_to_swara(pitch)

                if swara_result is None:
                    continue

                # --------------------------------------
                # MELODY TRACKING
                # --------------------------------------

                note_change = tracker.add_swara(swara_result)

                if note_change is not None:

                    # Play harmonium note
                    controller.play_swara(swara_result)

                    print(
                        f"Pitch: {pitch:.2f} Hz | "
                        f"Swara: {swara_result['swara']} | "
                        f"Octave: {swara_result['octave']} | "
                        f"Saptak: {swara_result.get('saptak', 'Unknown')}"
                    )

    except KeyboardInterrupt:

        print("\nStopping MelodyMate AI...")

    except Exception as error:

        print("\nIntegration Error:", error)

    finally:

        # ==========================================
        # SAVE FINAL MELODY
        # ==========================================

        if tracker is not None:

            tracker.end_note()

            melody = tracker.get_melody()

            print("\n========== RECORDED MELODY ==========")

            for index, note in enumerate(melody, start=1):

                print(
                    f"{index}. {note['swara']} | "
                    f"Octave: {note['octave']} | "
                    f"Duration: {note['duration']} sec"
                )

            if melody:

                save_melody(melody)

            else:

                print("No melody was recorded.")

        # ==========================================
        # CLOSE HARMONIUM
        # ==========================================

        if controller is not None:

            controller.close()

        print("\nIntegration test stopped.")


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main()
