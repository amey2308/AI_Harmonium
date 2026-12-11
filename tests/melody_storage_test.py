
from src.melody.melody_tracking import MelodyTracker
from src.melody.melody_storage import MelodyStorage


def run_test():

    print("\n================================")
    print("       MELODY STORAGE TEST")
    print("================================\n")

    # STEP 1: Generate a sample melody
    print("Step 1: Generating melody...")

    tracker = MelodyTracker(
        stable_frames=3,
        silence_timeout=0.30
    )

    notes = [
        "Sa", "Re", "Ga", "Ma", "Pa",
        "Ma", "Ga", "Re", "Sa"
    ]

    timestamp = 0.0

    for swara in notes:
        for frame in range(3):
            tracker.add_swara(
                {
                    "swara": swara,
                    "octave": 0,
                    "frequency": 130.81
                },
                timestamp=timestamp
            )
            timestamp += 0.05

        timestamp += 0.20

    tracker.finish(timestamp=timestamp)

    melody = tracker.get_melody()

    print("Generated notes:", len(melody))

    if len(melody) != 9:
        raise AssertionError("Melody generation failed!")

    # STEP 2: Save melody
    print("\nStep 2: Saving melody...")

    storage = MelodyStorage()

    saved_record = storage.save_melody(
        melody,
        melody_name="Ascending Descending Sargam"
    )

    print("Melody saved successfully!")
    print("Melody ID:", saved_record["melody_id"])
    print("Melody name:", saved_record["melody_name"])
    print("Total notes:", saved_record["total_notes"])

    # STEP 3: Check JSON file
    print("\nStep 3: Checking JSON file...")

    if not storage.file_path.exists():
        raise FileNotFoundError("Melody JSON file was not created!")

    print("JSON file:", storage.file_path)
    print("JSON file exists: YES")

    # STEP 4: Retrieve all melodies
    print("\nStep 4: Retrieving melody history...")

    history = storage.get_all_melodies()

    if not history:
        raise AssertionError("No melody records found!")

    print("Total saved melodies:", len(history))

    # STEP 5: Retrieve a specific melody
    print("\nStep 5: Retrieving specific melody...")

    retrieved = storage.get_melody_by_id(
        saved_record["melody_id"]
    )

    if retrieved is None:
        raise AssertionError("Melody retrieval failed!")

    print("Melody retrieved successfully!")

    # STEP 6: Verify the sequence
    print("\nStep 6: Verifying melody sequence...")

    expected = [
        "Sa", "Re", "Ga", "Ma", "Pa",
        "Ma", "Ga", "Re", "Sa"
    ]

    actual = [
        note["swara"] for note in retrieved["notes"]
    ]

    print("Expected:", " ".join(expected))
    print("Actual:  ", " ".join(actual))

    if actual != expected:
        raise AssertionError("Melody sequence does not match!")

    if retrieved["total_notes"] != 9:
        raise AssertionError("Incorrect total note count!")

    print("\n================================")
    print(" ALL TESTS PASSED SUCCESSFULLY")
    print(" TEST STATUS: PASS")
    print("================================\n")


if __name__ == "__main__":
    try:
        run_test()

    except Exception as error:
        print("\nTEST STATUS: FAILED")
        print("Error:", error)
        raise
