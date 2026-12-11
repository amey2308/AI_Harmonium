
import numpy as np
import librosa

SAMPLE_RATE = 44100
MIN_FREQUENCY = 70
MAX_FREQUENCY = 700
FRAME_LENGTH = 4096
HOP_LENGTH = 512

MIN_RMS = 0.0005
MIN_PERIODICITY = 0.60
MAX_RELATIVE_DEVIATION = 0.06


def calculate_rms(audio):
    return float(np.sqrt(np.mean(np.square(audio, dtype=np.float64))))


def calculate_periodicity(audio, frequency):
    lag = int(round(SAMPLE_RATE / frequency))

    if lag < 2 or lag >= len(audio) - 1:
        return 0.0

    first = audio[:-lag]
    second = audio[lag:]

    denominator = np.sqrt(
        float(np.dot(first, first)) *
        float(np.dot(second, second))
    )

    if denominator <= 1e-12:
        return 0.0

    return float(np.dot(first, second) / denominator)


def detect_pitch(audio_data):

    audio = np.asarray(
        audio_data,
        dtype=np.float32
    ).flatten()

    if len(audio) < FRAME_LENGTH:
        return None

    audio = audio[-FRAME_LENGTH:]

    audio = audio - np.mean(audio)

    if not np.all(np.isfinite(audio)):
        return None

    rms = calculate_rms(audio)

    if rms < MIN_RMS:
        return None

    try:

        frequencies = librosa.yin(
            audio,
            fmin=MIN_FREQUENCY,
            fmax=MAX_FREQUENCY,
            sr=SAMPLE_RATE,
            frame_length=FRAME_LENGTH,
            hop_length=HOP_LENGTH
        )

        frequencies = frequencies[
            np.isfinite(frequencies)
        ]

        frequencies = frequencies[
            (frequencies >= MIN_FREQUENCY) &
            (frequencies <= MAX_FREQUENCY)
        ]

        if len(frequencies) == 0:
            return None

        median_frequency = float(
            np.median(frequencies)
        )

        deviations = np.abs(
            frequencies - median_frequency
        )

        median_deviation = float(
            np.median(deviations)
        )

        if median_frequency <= 0:
            return None

        if median_deviation > (
            median_frequency * MAX_RELATIVE_DEVIATION
        ):
            return None

        periodicity = calculate_periodicity(
            audio,
            median_frequency
        )

        if periodicity < MIN_PERIODICITY:
            return None

        return median_frequency

    except Exception as error:

        print("Pitch detection error:", error)

        return None
