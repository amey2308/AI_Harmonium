
from src.music.midi_mapper import SwaraToMidi
from src.harmonium.harmonium_player import HarmoniumPlayer


class HarmoniumController:

    def __init__(self, sa_midi_note=60):
        self.midi_mapper = SwaraToMidi(sa_midi_note)
        self.player = HarmoniumPlayer()
        self.current_midi_note = None

        print("Harmonium Controller Ready!")

    def play_swara(self, swara_result):

        if swara_result is None:
            self.stop()
            return

        midi_result = self.midi_mapper.convert(swara_result)

        if midi_result is None:
            self.stop()
            return

        midi_note = midi_result["midi_note"]

        if midi_note != self.current_midi_note:
            self.player.play_note(midi_note)
            self.current_midi_note = midi_note

            print(
                f"Harmonium: {midi_result['swara']} "
                f"| MIDI: {midi_note}"
            )

    def stop(self):

        if self.current_midi_note is not None:
            self.player.stop_note()
            self.current_midi_note = None

    def close(self):
        self.stop()
        self.player.close()
        print("Harmonium Controller Closed!")
