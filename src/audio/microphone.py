
import sounddevice as sd
import numpy as np
import queue

SAMPLE_RATE = 44100
CHANNELS = 1

# 2048 samples required for our pitch detection
BLOCK_SIZE = 2048

audio_queue = queue.Queue(maxsize=20)


def audio_callback(indata, frames, time_info, status):

    if status:
        print("Audio status:", status)

    audio_data = indata.copy()

    try:
        audio_queue.put_nowait(audio_data)

    except queue.Full:
        try:
            audio_queue.get_nowait()
            audio_queue.put_nowait(audio_data)

        except (queue.Empty, queue.Full):
            pass


def start_microphone():

    print("\nMELODYMATE AI - MICROPHONE TEST")
    print("Speak or sing into your microphone.")
    print("Press Ctrl + C to stop.\n")

    try:

        with sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            blocksize=BLOCK_SIZE,
            dtype="float32",
            callback=audio_callback
        ):

            while True:

                audio_data = audio_queue.get(timeout=2)

                audio = audio_data.flatten()

                rms = np.sqrt(np.mean(audio ** 2))

                db = 20 * np.log10(rms + 1e-10)

                print(
                    f"Microphone Level: {db:.2f} dB "
                    f"| Samples: {len(audio)}"
                )

    except KeyboardInterrupt:

        print("\nMicrophone stopped.")

    except Exception as error:

        print("Microphone Error:", error)


if __name__ == "__main__":
    start_microphone()
