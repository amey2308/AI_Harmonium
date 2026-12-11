
import fluidsynth
import sounddevice as sd
import numpy as np
import time

SAMPLE_RATE = 44100

print("Initializing AI Harmonium audio...")

# Initialize FluidSynth without starting its audio driver
fs = fluidsynth.Synth(samplerate=SAMPLE_RATE)

# Load SoundFont
sfid = fs.sfload("database/soundfonts/harmonium.sf2")

if sfid == -1:
    raise RuntimeError("Could not load harmonium SoundFont")

fs.program_select(0, sfid, 0, 0)

# Generate audio and send it to Windows speakers
def audio_callback(outdata, frames, time_info, status):
    samples = fs.get_samples(frames)
    audio = np.asarray(samples, dtype=np.int16)
    audio = audio.reshape(-1, 2).astype(np.float32) / 32768.0
    outdata[:] = audio

print("Playing harmonium note...")

try:
    with sd.OutputStream(
        samplerate=SAMPLE_RATE,
        channels=2,
        dtype="float32",
        callback=audio_callback
    ):
        fs.noteon(0, 60, 100)
        time.sleep(3)

        fs.noteoff(0, 60)
        time.sleep(1)

finally:
    fs.delete()

print("Audio test completed!")
