
import sounddevice as sd
import numpy as np

SAMPLE_RATE = 44100

print("Microphone Level Test")
print("Speak or sing for 10 seconds...\n")

def callback(indata, frames, time_info, status):
    audio = indata[:, 0]

    rms = np.sqrt(np.mean(audio ** 2))
    db = 20 * np.log10(max(rms, 1e-10))

    print(f"RMS: {rms:.5f} | Level: {db:.2f} dB")

with sd.InputStream(
    samplerate=SAMPLE_RATE,
    channels=1,
    dtype="float32",
    callback=callback
):
    import time
    time.sleep(10)

print("\nMicrophone test completed.")
