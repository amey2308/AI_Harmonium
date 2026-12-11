
class SwaraToMidi:

    def __init__(self, sa_midi_note):
        self.sa_midi_note = int(sa_midi_note)

    def convert(self, swara_result):

        if swara_result is None:
            return None

        semitones = swara_result.get("semitones_from_sa")

        if semitones is None:
            return None

        midi_note = self.sa_midi_note + int(semitones)

        return {
            "swara": swara_result.get("swara"),
            "octave": swara_result.get("octave", 0),
            "midi_note": midi_note
        }
