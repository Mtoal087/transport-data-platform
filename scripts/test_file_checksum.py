from pathlib import Path
from tempfile import TemporaryDirectory

from transport_pipeline.ingestion.gtfs_static import calculate_file_checksum


def main() -> None:
    zip_directory = Path("data/raw/gtfs_static")
    zip_files = list(zip_directory.glob("*.zip"))

    if not zip_files:
        raise FileNotFoundError("No GTFS ZIP files found")

    zip_path = zip_files[0]
    checksum_1 = calculate_file_checksum(zip_path)

    print(f"File: {zip_path}")
    print(f"SHA-256: {checksum_1}")

    assert len(checksum_1) == 64, "Length of checksum_1 must equal 64!"
    checksum_2 = calculate_file_checksum(zip_path)
    assert checksum_2 == checksum_1, "Checksum_2 doesn't equal checksum_1!"
    print("Checksum consistency test passed!")

    # test 2 - missing file
    missing_file = Path("data/raw/gtfs_static/missing.zip")
    try:
        calculate_file_checksum(missing_file)
    except FileNotFoundError:
        print("Missing file test passed!")
    else:
        raise AssertionError("Expected file not found error")

    with TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)

        file_a = temp_path / "file_a.txt"
        file_b = temp_path / "file_b.txt"

        file_a.write_text("Metro Transit")
        file_b.write_text("Different Transit Data")

        c1 = calculate_file_checksum(file_a)
        c2 = calculate_file_checksum(file_b)

        assert c1 != c2, "Checksums should be different!"
        print("Different file contents test passed!")


if __name__ == "__main__":
    main()