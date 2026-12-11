
import numpy as np


class AutomaticSaDetector:

    def __init__(self):
        self.detected_pitches = []

    def add_pitch(self, frequency):

        if frequency is None:
            return

        if not np.isfinite(frequency):
            return

        if 70 <= frequency <= 1000:
            self.detected_pitches.append(float(frequency))

    def reset(self):
        self.detected_pitches.clear()

    def detect_sa(self):

        if len(self.detected_pitches) < 10:
            return None

        pitches = np.array(self.detected_pitches)

        # Calculate median frequency
        median_pitch = np.median(pitches)

        # Calculate deviation from median
        deviations = np.abs(pitches - median_pitch)
        mad = np.median(deviations)

        # Remove unstable readings
        if mad == 0:
            stable_pitches = pitches
        else:
            stable_pitches = pitches[deviations <= 3 * mad]

        if len(stable_pitches) < 10:
            return None

        # Estimate Sa frequency
        sa_frequency = float(np.median(stable_pitches))

        # Convert frequency into MIDI note
        midi_note = round(
            69 + 12 * np.log2(sa_frequency / 440)
        )

        # Calculate nearest equal-tempered reference
        reference_frequency = 440 * (
            2 ** ((midi_note - 69) / 12)
        )

        confidence = len(stable_pitches) / len(pitches)

        return {
            "sa_frequency": round(sa_frequency, 2),
            "midi_note": midi_note,
            "reference_frequency": round(reference_frequency, 2),
            "confidence": round(confidence * 100, 2),
            "samples_used": len(stable_pitches),
            "total_samples": len(pitches)
        }
