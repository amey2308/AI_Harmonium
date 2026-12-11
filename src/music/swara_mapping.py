
import numpy as np


class SwaraMapper:

    # 12 semitones in one octave
    SWARA_MAP = {
        0: "Sa",
        1: "Komal Re",
        2: "Shuddha Re",
        3: "Komal Ga",
        4: "Shuddha Ga",
        5: "Shuddha Ma",
        6: "Tivra Ma",
        7: "Pa",
        8: "Komal Dha",
        9: "Shuddha Dha",
        10: "Komal Ni",
        11: "Shuddha Ni"
    }

    def __init__(self, sa_frequency):
        if not isinstance(sa_frequency, (int, float)):
            raise ValueError("Sa frequency must be a number")

        if not np.isfinite(sa_frequency) or sa_frequency <= 0:
            raise ValueError("Sa frequency must be positive")

        self.sa_frequency = float(sa_frequency)

    def frequency_to_swara(self, frequency):

        if frequency is None:
            return None

        if not np.isfinite(frequency) or frequency <= 0:
            return None

        # Calculate semitone distance from Sa
        semitones = 12 * np.log2(
            frequency / self.sa_frequency
        )

        # Find nearest Swara
        midi_distance = int(round(semitones))

        swara_index = midi_distance % 12
        octave = midi_distance // 12

        swara_name = self.SWARA_MAP[swara_index]

        return {
            "swara": swara_name,
            "octave": octave,
            "frequency": round(float(frequency), 2),
            "semitones_from_sa": midi_distance
        }

    def get_swara_frequency(self, swara_name, octave=0):

        reverse_map = {
            name: index
            for index, name in self.SWARA_MAP.items()
        }

        if swara_name not in reverse_map:
            raise ValueError("Invalid Swara name")

        semitones = reverse_map[swara_name] + (12 * octave)

        frequency = self.sa_frequency * (
            2 ** (semitones / 12)
        )

        return round(frequency, 2)
