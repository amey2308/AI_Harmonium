
import sounddevice as sd
import numpy as np
import librosa
from collections import deque

SAMPLE_RATE = 44100
BLOCK_SIZE = 8192

pitch_history = deque(maxlen=3)

print("\nMELODYMATE AI - STABLE PITCH TEST")
print("Sing one steady note, then change to another note.")
print("Press Ctrl + C to stop.\n")

try:
    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        blocksize=BLOCK_SIZE,
        dtype="float32"
    ) as stream:

        while True:
            audio_data, overflowed = stream.read(BLOCK_SIZE)
            audio = audio_data.flatten()

            rms = np.sqrt(np.mean(audio ** 2))

            if rms < 0.001:
                pitch_history.clear()
                print("Waiting for voice...")
                continue

            pitches = librosa.yin(
                audio,
                fmin=80,
                fmax=500,
                sr=SAMPLE_RATE,
                frame_length=4096,
                hop_length=1024
            )

            valid_pitches = pitches[np.isfinite(pitches)]

            if len(valid_pitches) == 0:
                continue

            raw_pitch = float(np.median(valid_pitches))

            # Reject sudden jumps, but allow a new note to start
            if len(pitch_history) >= 3:
                previous = float(np.median(pitch_history))
                difference = abs(
                    12 * np.log2(raw_pitch / previous)
                )

                if difference > 5:
                    print("New pitch detected - resetting history")
                    pitch_history.clear()

            pitch_history.append(raw_pitch)

            if len(pitch_history) < 3:
                continue

            stable_pitch = float(np.median(pitch_history))
            note = librosa.hz_to_note(stable_pitch)

            print(
                f"Raw: {raw_pitch:.2f} Hz"
                f" | Stable: {stable_pitch:.2f} Hz"
                f" | Note: {note}"
            )

except KeyboardInterrupt:
    print("\nPitch test stopped.")

except Exception as error:
    print("Error:", error)
