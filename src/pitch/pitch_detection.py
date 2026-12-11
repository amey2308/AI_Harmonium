
import numpy as np
import librosa

# ==========================================
# CONFIGURATION
# ==========================================

SAMPLE_RATE = 44100

MIN_FREQUENCY = 70
MAX_FREQUENCY = 700

FRAME_LENGTH = 4096
HOP_LENGTH = 512

MIN_CONFIDENCE = 0.80


# ==========================================
# PITCH DETECTION
# ==========================================

def detect_pitch(audio_data):

    audio = np.asarray(
        audio_data,
        dtype=np.float32
    ).flatten()

    # Check audio length.
    if len(audio) < FRAME_LENGTH:
        return None

    # Remove DC offset.
    audio = audio - np.mean(audio)

    # Check loudness.
    rms = float(np.sqrt(np.mean(audio ** 2)))

    if rms < 0.0005:
        return None

    # Detect pitch using YIN.
    try:

        frequencies = librosa.yin(
            audio,
            fmin=MIN_FREQUENCY,
            fmax=MAX_FREQUENCY,
            sr=SAMPLE_RATE,
            frame_length=FRAME_LENGTH,
            hop_length=HOP_LENGTH
        )

        # Remove invalid values.
        frequencies = frequencies[
            np.isfinite(frequencies)
        ]

        frequencies = frequencies[
            (frequencies >= MIN_FREQUENCY) &
            (frequencies <= MAX_FREQUENCY)
        ]

        if len(frequencies) == 0:
            return None

        # Calculate median frequency.
        frequency = float(np.median(frequencies))

        # Calculate pitch stability.
        deviations = np.abs(frequencies - frequency)

        median_deviation = float(
            np.median(deviations)
        )

        # Reject highly unstable frames.
        if median_deviation > frequency * 0.08:
            return None

        return frequency

    except Exception as error:

        print("Pitch detection error:", error)

        return None
