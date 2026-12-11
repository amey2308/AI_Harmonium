
from src.melody.melody_tracking import MelodyTracker


tracker = MelodyTracker(
    stable_frames=3,
    silence_timeout=0.30
)

# Simulated Swara sequence
notes = [
    ("Sa", 0),
    ("Re", 0),
    ("Ga", 0),
    ("Ma", 0),
    ("Pa", 0),
    ("Ma", 0),
    ("Ga", 0),
    ("Re", 0),
    ("Sa", 0)
]

timestamp = 0.0

print("\nMELODY TRACKING TEST\n")

for swara, octave in notes:

    # Send three observations to confirm stability
    for frame in range(3):

        result = tracker.add_swara(
            {
                "swara": swara,
                "octave": octave,
                "frequency": 130.81
            },
            timestamp=timestamp
        )

        if result:
            print("Completed:", result)

        timestamp += 0.05

    # Simulate a gap between musical notes
    timestamp += 0.20

# Finish the final note
tracker.finish(timestamp=timestamp)

print("\nFINAL MELODY SEQUENCE\n")

for index, note in enumerate(tracker.get_melody(), start=1):
    print(
        f"{index}. {note['swara']} | "
        f"Octave: {note['octave']} | "
        f"Duration: {note['duration']} sec"
    )

print("\nTotal Notes:", len(tracker.get_melody()))

if len(tracker.get_melody()) == 9:
    print("TEST STATUS: PASS")
else:
    print("TEST STATUS: CHECK FAILED")
