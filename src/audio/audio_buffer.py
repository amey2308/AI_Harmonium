
import numpy as np
import threading


class AudioBuffer:
    def __init__(self, buffer_size=4096):
        if buffer_size <= 0:
            raise ValueError("Buffer size must be positive")

        self.buffer_size = buffer_size

        # Fixed-size rolling audio buffer
        self.buffer = np.zeros(
            self.buffer_size,
            dtype=np.float32
        )

        self.write_position = 0
        self.total_samples = 0

        # Protect buffer during simultaneous access
        self.lock = threading.Lock()

    def add_samples(self, audio_data):
        """
        Add new microphone audio samples to the buffer.
        Older samples are automatically overwritten.
        """

        audio = np.asarray(
            audio_data,
            dtype=np.float32
        ).flatten()

        if len(audio) == 0:
            return

        with self.lock:

            # If input is larger than the buffer,
            # keep only the newest samples.
            if len(audio) >= self.buffer_size:

                self.buffer[:] = audio[-self.buffer_size:]

                self.write_position = 0
                self.total_samples += len(audio)

                return

            # Calculate space available before buffer end.
            first_part = min(
                len(audio),
                self.buffer_size - self.write_position
            )

            # Write first section.
            self.buffer[
                self.write_position:
                self.write_position + first_part
            ] = audio[:first_part]

            # Write remaining samples from buffer beginning.
            remaining = len(audio) - first_part

            if remaining > 0:

                self.buffer[:remaining] = audio[first_part:]

            # Update circular write position.
            self.write_position = (
                self.write_position + len(audio)
            ) % self.buffer_size

            self.total_samples += len(audio)

    def get_latest(self, sample_count=None):
        """
        Return the latest requested number of samples
        in chronological order.
        """

        if sample_count is None:
            sample_count = self.buffer_size

        if not 0 < sample_count <= self.buffer_size:
            raise ValueError("Invalid sample count")

        with self.lock:

            # Check whether enough audio is available.
            if self.total_samples < sample_count:
                return None

            # Calculate starting position.
            start = (
                self.write_position - sample_count
            ) % self.buffer_size

            # Case 1: Data is stored continuously.
            if start + sample_count <= self.buffer_size:

                result = self.buffer[
                    start:start + sample_count
                ].copy()

            # Case 2: Data wraps around the buffer.
            else:

                first_part = self.buffer[start:]

                second_part = self.buffer[
                    :sample_count - len(first_part)
                ]

                result = np.concatenate(
                    (first_part, second_part)
                )

            return result

    def clear(self):
        """
        Clear all stored audio samples.
        """

        with self.lock:

            self.buffer.fill(0)

            self.write_position = 0
            self.total_samples = 0
