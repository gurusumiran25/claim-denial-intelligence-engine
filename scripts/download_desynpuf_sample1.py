"""Download the seven retrievable CMS DE-SynPUF Sample 1 source files.

CMS currently links the 2010 Sample 1 beneficiary file to Sample 20; this
script deliberately does not mix that mismatched file into Sample 1. Raw data
remain gitignored. PDE is downloaded for completeness but is not a model input.
"""
from __future__ import annotations

import io
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

RAW = Path("data/raw/desynpuf")
CMS_DOWNLOADS = (
    "https://www.cms.gov/Research-Statistics-Data-and-Systems/"
    "Downloadable-Public-Use-Files/SynPUFs/Downloads/"
)
FILES = {
    "DE1_0_2008_Beneficiary_Summary_File_Sample_1.csv": (
        CMS_DOWNLOADS + "DE1_0_2008_Beneficiary_Summary_File_Sample_1.zip"
    ),
    "DE1_0_2009_Beneficiary_Summary_File_Sample_1.csv": (
        CMS_DOWNLOADS + "DE1_0_2009_Beneficiary_Summary_File_Sample_1.zip"
    ),
    "DE1_0_2008_to_2010_Inpatient_Claims_Sample_1.csv": (
        CMS_DOWNLOADS + "DE1_0_2008_to_2010_Inpatient_Claims_Sample_1.zip"
    ),
    "DE1_0_2008_to_2010_Outpatient_Claims_Sample_1.csv": (
        CMS_DOWNLOADS + "DE1_0_2008_to_2010_Outpatient_Claims_Sample_1.zip"
    ),
    "DE1_0_2008_to_2010_Carrier_Claims_Sample_1A.csv": (
        "https://downloads.cms.gov/files/"
        "DE1_0_2008_to_2010_Carrier_Claims_Sample_11A.csv.zip"
    ),
    "DE1_0_2008_to_2010_Carrier_Claims_Sample_1B.csv": (
        "https://downloads.cms.gov/files/"
        "DE1_0_2008_to_2010_Carrier_Claims_Sample_1B.zip"
    ),
    "DE1_0_2008_to_2010_Prescription_Drug_Events_Sample_1.csv": (
        "https://downloads.cms.gov/files/"
        "DE1_0_2008_to_2010_Prescription_Drug_Events_Sample_1.zip"
    ),
}


def download(url: str) -> bytes:
    request = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0 (compatible; DE-SynPUF-downloader/1.0)"}
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                payload = response.read()
            if not payload.startswith(b"PK"):
                raise ValueError(f"CMS response was not a ZIP archive: {url}")
            return payload
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"Could not download {url}")


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for expected_csv, url in FILES.items():
        destination = RAW / expected_csv
        if destination.exists() and destination.stat().st_size > 0:
            print(f"Already present: {expected_csv} ({destination.stat().st_size:,} bytes)")
            continue
        print(f"Downloading {url.rsplit('/', 1)[-1]}", flush=True)
        archive = zipfile.ZipFile(io.BytesIO(download(url)))
        csv_members = [name for name in archive.namelist() if name.lower().endswith(".csv")]
        if len(csv_members) != 1:
            raise RuntimeError(f"Expected one CSV in {url}; found {csv_members}")
        with archive.open(csv_members[0]) as source, destination.open("wb") as target:
            while chunk := source.read(8 * 1024 * 1024):
                target.write(chunk)
        print(f"Extracted {expected_csv}: {destination.stat().st_size:,} bytes", flush=True)

    missing = [name for name in FILES if not (RAW / name).is_file()]
    if missing:
        raise FileNotFoundError(f"Missing required CMS CSVs: {missing}")
    print(
        f"Verified {len(FILES)} retrievable CMS Sample 1 CSV inputs. "
        "CMS does not currently expose the 2010 Sample 1 beneficiary file; "
        "the download page links to Sample 20, which is intentionally excluded."
    )


if __name__ == "__main__":
    main()
