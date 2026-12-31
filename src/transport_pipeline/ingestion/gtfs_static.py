
import hashlib
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from shutil import copyfileobj
from tempfile import NamedTemporaryFile
from zipfile import BadZipFile, ZipFile, is_zipfile

import requests
import structlog

from transport_pipeline.common.config import get_settings

logger = structlog.get_logger(__name__)


def download_gtfs_feed(
    output_dir: Path = Path("data/raw/gtfs_static"),
) -> Path:
    """
    Download and validate the latest GTFS static feed.

    Args:
        output_dir: Directory where the original ZIP archive is stored.

    Returns:
        Path to the downloaded GTFS ZIP archive.
    """
    settings = get_settings()

    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    output_path = output_dir / f"gtfs_static_{timestamp}.zip"

    logger.info(
        "gtfs_download_started",
        source_url=settings.gtfs_static_url,
    )

    try:
        with NamedTemporaryFile(
            dir=output_dir,
            suffix=".part",
            delete=False,
        ) as temp_file:
            temp_path = Path(temp_file.name)

        try:
            with requests.get(
                settings.gtfs_static_url,
                timeout=settings.gtfs_download_timeout_seconds,
                stream=True,
            ) as response:
                response.raise_for_status()

                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        with temp_path.open("ab") as file:
                            file.write(chunk)

            if not is_zipfile(temp_path):
                raise ValueError("Downloaded file is not a valid ZIP archive")

            with ZipFile(temp_path, "r") as archive:
                bad_file = archive.testzip()

                if bad_file is not None:
                    raise BadZipFile(
                        f"Corrupted file inside GTFS archive: {bad_file}"
                    )

            temp_path.replace(output_path)

        finally:
            temp_path.unlink(missing_ok=True)

        logger.info(
            "gtfs_download_completed",
            file_path=str(output_path),
            file_size_bytes=output_path.stat().st_size,
        )

        return output_path

    except (requests.RequestException, ValueError, BadZipFile, OSError):
        logger.exception("gtfs_download_failed")
        raise


def extract_gtfs_feed(
    zip_path: Path,
    output_dir: Path | None = None,
) -> Path:
    """
    Extract a GTFS ZIP archive into a separate directory.

    Args:
        zip_path: Path to the downloaded GTFS archive.
        output_dir: Destination directory for extracted files.

    Returns:
        Path to the extraction directory.
    """
    if not zip_path.is_file():
        raise FileNotFoundError(f"GTFS archive not found: {zip_path}")

    if output_dir is None:
        output_dir = zip_path.parent / "extracted"

    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir.resolve()

    logger.info(
        "gtfs_extraction_started",
        archive=str(zip_path),
        output_dir=str(output_dir),
    )

    extracted_files = []

    try:
        with ZipFile(zip_path, "r") as archive:
            for member in archive.infolist():
                member_path = PurePosixPath(member.filename)

                if member_path.is_absolute() or ".." in member_path.parts:
                    raise ValueError(
                        f"Unsafe file path in GTFS archive: {member.filename}"
                    )

                if member.is_dir():
                    continue

                target_path = (output_dir / Path(*member_path.parts)).resolve()

                if not target_path.is_relative_to(destination):
                    raise ValueError(
                        f"Unsafe extraction destination: {member.filename}"
                    )

                target_path.parent.mkdir(parents=True, exist_ok=True)

                with archive.open(member) as source:
                    with target_path.open("wb") as target:
                        copyfileobj(source, target)

                extracted_files.append(target_path.name)

    except (BadZipFile, OSError, ValueError):
        logger.exception("gtfs_extraction_failed")
        raise

    logger.info(
        "gtfs_extraction_completed",
        extracted_file_count=len(extracted_files),
        extracted_files=extracted_files,
    )

    return output_dir

def calculate_file_checksum(file_path: Path) -> str:
    digest = hashlib.sha256()
    with file_path.open("rb") as file:
        while True:
            chunk = file.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()

