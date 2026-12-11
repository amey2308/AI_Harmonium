
import sounddevice as sd
import numpy as np
import librosa

SAMPLE_RATE = 44100
BLOCK_SIZE = 4096

print("\nMELODYMATE AI - LIVE PITCH TEST")
print("Sing one steady note for a few seconds.")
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
                print("Waiting for voice...")
                continue

            pitches = librosa.yin(
                audio,
                fmin=70,
                fmax=1000,
                sr=SAMPLE_RATE,
                frame_length=2048,
                hop_length=512
            )

            frequency = float(np.median(pitches))

            if np.isfinite(frequency):
                note = librosa.hz_to_note(frequency)

                print(
                    f"Pitch: {frequency:.2f} Hz"
                    f" | Note: {note}"
                    f" | RMS: {rms:.4f}"
                )

except KeyboardInterrupt:
    print("\nPitch test stopped.")

except Exception as error:
    print("Error:", error)
