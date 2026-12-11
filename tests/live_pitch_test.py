
import sounddevice as sd
import numpy as np
import librosa
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import queue
import threading
import time
from collections import deque

SAMPLE_RATE = 44100
BLOCK_SIZE = 1024
WINDOW_SIZE = 4096
RMS_THRESHOLD = 0.0005

audio_queue = queue.Queue(maxsize=20)

times = deque(maxlen=300)
raw_pitches = deque(maxlen=7)
smooth_pitches = deque(maxlen=300)

audio_buffer = np.zeros(WINDOW_SIZE, dtype=np.float32)

start_time = time.time()
last_analysis = 0
smoothed_pitch = None

# Microphone callback
def audio_callback(indata, frames, time_info, status):
    try:
        audio_queue.put_nowait(indata[:, 0].copy())
    except queue.Full:
        pass


# Pitch detection thread
def pitch_worker():
    global audio_buffer, last_analysis, smoothed_pitch

    while True:
        try:
            block = audio_queue.get(timeout=1)
        except queue.Empty:
            continue

        audio_buffer = np.roll(audio_buffer, -len(block))
        audio_buffer[-len(block):] = block

        now = time.time()

        if now - last_analysis < 0.1:
            continue

        last_analysis = now

        audio = audio_buffer.copy()
        rms = np.sqrt(np.mean(audio ** 2))

        if rms < RMS_THRESHOLD:
            frequency = np.nan
            raw_pitches.clear()
            smoothed_pitch = None
        else:
            try:
                pitches = librosa.yin(
                    audio,
                    fmin=70,
                    fmax=1000,
                    sr=SAMPLE_RATE,
                    frame_length=2048,
                    hop_length=512
                )

                frequency = float(np.median(pitches))

                if not np.isfinite(frequency):
                    frequency = np.nan

            except Exception:
                frequency = np.nan

        if np.isfinite(frequency):
            raw_pitches.append(frequency)
            median_pitch = float(np.median(raw_pitches))

            if smoothed_pitch is None:
                smoothed_pitch = median_pitch
            else:
                alpha = 0.25
                smoothed_pitch = (
                    alpha * median_pitch
                    + (1 - alpha) * smoothed_pitch
                )

            output_pitch = smoothed_pitch

        else:
            output_pitch = np.nan

        elapsed = time.time() - start_time

        times.append(elapsed)
        smooth_pitches.append(output_pitch)


# Start pitch worker
threading.Thread(
    target=pitch_worker,
    daemon=True
).start()


# Graph
fig, ax = plt.subplots(figsize=(11, 6))

line, = ax.plot([], [], linewidth=2, label="Smoothed pitch")

ax.set_title("MelodyMate AI - Smooth Live Pitch Detection")
ax.set_xlabel("Time (seconds)")
ax.set_ylabel("Frequency (Hz)")
ax.set_ylim(70, 1000)
ax.set_xlim(0, 10)
ax.grid(True)
ax.legend()

pitch_text = ax.text(
    0.02, 0.95,
    "Pitch: Waiting...",
    transform=ax.transAxes
)


def update(frame):

    if not times:
        return line, pitch_text

    x = np.array(times)
    y = np.array(smooth_pitches)

    line.set_data(x, y)

    latest_time = x[-1]

    ax.set_xlim(
        max(0, latest_time - 10),
        max(10, latest_time)
    )

    valid = y[np.isfinite(y)]

    if len(valid):
        pitch_text.set_text(
            f"Smoothed Pitch: {valid[-1]:.2f} Hz"
        )
    else:
        pitch_text.set_text("Pitch: No voice detected")

    return line, pitch_text


print("Starting smooth pitch detection...")
print("Sing different notes. Close the graph to stop.")

with sd.InputStream(
    samplerate=SAMPLE_RATE,
    channels=1,
    blocksize=BLOCK_SIZE,
    dtype="float32",
    callback=audio_callback
):
    ani = animation.FuncAnimation(
        fig,
        update,
        interval=50,
        blit=False,
        cache_frame_data=False
    )

    plt.tight_layout()
    plt.show()

print("Pitch detection stopped.")
