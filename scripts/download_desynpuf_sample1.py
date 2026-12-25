"""Download and extract the seven CMS DE-SynPUF Sample 1 source files.

Only public CMS synthetic data is downloaded. Extracted CSVs stay under data/raw
(which is gitignored) and are never committed.
"""
from __future__ import annotations

import io
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

RAW = Path("data/raw/desynpuf")
BASE = "https://downloads.cms.gov/files/"
FILES = {
    "DE1_0_2008_Beneficiary_Summary_File_Sample_1.csv": "DE1_0_2008_Beneficiary_Summary_File_Sample_1.zip",
    "DE1_0_2009_Beneficiary_Summary_File_Sample_1.csv": "DE1_0_2009_Beneficiary_Summary_File_Sample_1.zip",
    "DE1_0_2010_Beneficiary_Summary_File_Sample_1.csv": "DE1_0_2010_Beneficiary_Summary_File_Sample_1.zip",
    "DE1_0_2008_to_2010_Inpatient_Claims_Sample_1.csv": "DE1_0_2008_to_2010_Inpatient_Claims_Sample_1.zip",
    "DE1_0_2008_to_2010_Outpatient_Claims_Sample_1.csv": "DE1_0_2008_to_2010_Outpatient_Claims_Sample_1.zip",
    "DE1_0_2008_to_2010_Carrier_Claims_Sample_1A.csv": "DE1_0_2008_to_2010_Carrier_Claims_Sample_1A.zip",
    "DE1_0_2008_to_2010_Carrier_Claims_Sample_1B.csv": "DE1_0_2008_to_2010_Carrier_Claims_Sample_1B.zip",
}


def download(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "claim-denial-engine/1.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                payload = response.read()
            if not payload.startswith(b"PK"):
                raise ValueError(f"CMS response was not a ZIP archive: {url}")
            return payload
        except (urllib.error.URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"Could not download {url}")


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for expected_csv, archive_name in FILES.items():
        destination = RAW / expected_csv
        if destination.exists() and destination.stat().st_size > 0:
            print(f"Already present: {expected_csv} ({destination.stat().st_size:,} bytes)")
            continue
        url = BASE + archive_name
        print(f"Downloading {archive_name}", flush=True)
        archive = zipfile.ZipFile(io.BytesIO(download(url)))
        csv_members = [name for name in archive.namelist() if name.lower().endswith(".csv")]
        if len(csv_members) != 1:
            raise RuntimeError(
                f"Expected one CSV in {archive_name}; found {csv_members}"
            )
        with archive.open(csv_members[0]) as source, destination.open("wb") as target:
            while chunk := source.read(8 * 1024 * 1024):
                target.write(chunk)
        print(f"Extracted {expected_csv}: {destination.stat().st_size:,} bytes", flush=True)

    missing = [name for name in FILES if not (RAW / name).is_file()]
    if missing:
        raise FileNotFoundError(f"Missing required CMS CSVs: {missing}")
    print(f"Verified all {len(FILES)} CMS Sample 1 CSV inputs.")


if __name__ == "__main__":
    main()
