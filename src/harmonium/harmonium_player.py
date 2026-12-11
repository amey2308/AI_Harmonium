
import fluidsynth
import sounddevice as sd
import numpy as np
from pathlib import Path
import time


class HarmoniumPlayer:

    def __init__(self, sample_rate=44100):

        self.sample_rate = sample_rate
        self.current_note = None

        # Find project root directory
        project_root = Path(__file__).resolve().parents[2]

        # SoundFont location
        soundfont_path = (
            project_root / "database" / "soundfonts" / "harmonium.sf2"
        )

        if not soundfont_path.exists():
            raise FileNotFoundError(
                f"SoundFont not found: {soundfont_path}"
            )

        # Initialize FluidSynth
        self.fs = fluidsynth.Synth(
            samplerate=self.sample_rate
        )

        self.soundfont_id = self.fs.sfload(
            str(soundfont_path)
        )

        if self.soundfont_id < 0:
            raise RuntimeError("Could not load harmonium SoundFont")

        # Select harmonium instrument
        self.fs.program_select(
            0, self.soundfont_id, 0, 0
        )

        # Start audio output
        self.stream = sd.OutputStream(
            samplerate=self.sample_rate,
            channels=2,
            dtype="float32",
            callback=self.audio_callback,
            blocksize=0
        )

        self.stream.start()

        print("Harmonium Player Initialized!")

    def audio_callback(self, outdata, frames, time_info, status):

        samples = self.fs.get_samples(frames)

        audio = np.asarray(samples, dtype=np.float32)

        audio = audio.reshape(-1, 2) / 32768.0

        outdata[:] = audio

    def play_note(self, midi_note, velocity=100):

        if self.current_note is not None:
            self.fs.noteoff(0, self.current_note)

        self.current_note = int(midi_note)

        self.fs.noteon(
            0,
            self.current_note,
            int(velocity)
        )

        print(f"Playing MIDI Note: {self.current_note}")

    def stop_note(self):

        if self.current_note is not None:

            self.fs.noteoff(
                0,
                self.current_note
            )

            self.current_note = None

    def close(self):

        self.stop_note()

        if self.stream.active:
            self.stream.stop()

        self.stream.close()

        self.fs.delete()

        print("Harmonium Player Closed!")
