
import threading
from pathlib import Path

import fluidsynth
import sounddevice as sd
import numpy as np


class HarmoniumPlayer:

    def __init__(self, sample_rate=44100):

        self.sample_rate = sample_rate
        self.current_note = None

        self._lock = threading.RLock()
        self._closed = False

        project_root = Path(__file__).resolve().parents[2]

        soundfont_path = (
            project_root /
            "database" /
            "soundfonts" /
            "harmonium.sf2"
        )

        if not soundfont_path.exists():
            raise FileNotFoundError(
                f"SoundFont not found: {soundfont_path}"
            )

        self.fs = fluidsynth.Synth(
            samplerate=self.sample_rate
        )

        self.soundfont_id = self.fs.sfload(
            str(soundfont_path)
        )

        if self.soundfont_id < 0:
            self.fs.delete()
            raise RuntimeError(
                "Could not load harmonium SoundFont"
            )

        self.fs.program_select(
            0,
            self.soundfont_id,
            0,
            0
        )

        self.stream = sd.OutputStream(
            samplerate=self.sample_rate,
            channels=2,
            dtype="float32",
            callback=self.audio_callback,
            blocksize=0
        )

        self.stream.start()

        print("Harmonium Player Initialized!")

    def audio_callback(
        self,
        outdata,
        frames,
        time_info,
        status
    ):

        try:

            with self._lock:

                if self._closed:
                    outdata.fill(0)
                    return

                samples = self.fs.get_samples(frames)

            audio = np.asarray(
                samples,
                dtype=np.float32
            )

            audio = audio.reshape(-1, 2)

            outdata[:] = audio / 32768.0

        except Exception:
            outdata.fill(0)

    def play_note(self, midi_note, velocity=90):

        midi_note = int(midi_note)

        with self._lock:

            if self._closed:
                return

            if self.current_note == midi_note:
                return

            if self.current_note is not None:

                self.fs.noteoff(
                    0,
                    self.current_note
                )

            self.current_note = midi_note

            self.fs.noteon(
                0,
                midi_note,
                int(velocity)
            )

        print(
            f"Playing MIDI Note: {midi_note}"
        )

    def stop_note(self):

        with self._lock:

            if self._closed:
                return

            if self.current_note is not None:

                self.fs.noteoff(
                    0,
                    self.current_note
                )

                self.current_note = None

    def close(self):

        with self._lock:

            if self._closed:
                return

            if self.current_note is not None:

                self.fs.noteoff(
                    0,
                    self.current_note
                )

                self.current_note = None

        if self.stream.active:
            self.stream.stop()

        self.stream.close()

        with self._lock:

            self._closed = True

            self.fs.delete()

        print("Harmonium Player Closed!")
