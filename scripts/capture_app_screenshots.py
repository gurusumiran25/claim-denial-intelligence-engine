"""Capture reproducible screenshots of the Streamlit portfolio demo.

Run from the repository root after installing requirements-app.txt and Playwright:
    python scripts/capture_app_screenshots.py
"""

from __future__ import annotations

import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urljoin
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
URL = "http://127.0.0.1:8501"
OUTPUT = ROOT / "artifacts" / "screenshots"


def wait_for_app(process: subprocess.Popen[bytes], timeout: int = 90) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"Streamlit exited early with code {process.returncode}")
        try:
            with urlopen(f"{URL}/_stcore/health", timeout=2) as response:
                if response.status == 200:
                    return
        except (URLError, TimeoutError, OSError):
            time.sleep(1)
    raise TimeoutError("Streamlit did not become healthy within 90 seconds")


def safe_name(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "page"


def wait_for_page_content(page) -> None:
    """Wait until Streamlit has rendered the selected page, not just its shell."""
    page.locator('[data-testid="stMain"]').wait_for(state="visible", timeout=30_000)
    page.wait_for_function(
        """() => {
            const content = document.querySelector(
                '[data-testid="stMain"]'
            );
            return Boolean(content && content.innerText.trim().length > 80);
        }""",
        timeout=30_000,
    )
    page.wait_for_timeout(800)


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "app/streamlit_app.py",
            "--server.address=127.0.0.1",
            "--server.port=8501",
            "--server.headless=true",
            "--browser.gatherUsageStats=false",
        ],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.STDOUT,
    )
    try:
        wait_for_app(process)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page(viewport={"width": 1600, "height": 1000}, device_scale_factor=1)
            page.goto(URL, wait_until="domcontentloaded", timeout=60_000)
            page.get_by_text("Claims represented", exact=True).wait_for(timeout=60_000)
            page.screenshot(path=str(OUTPUT / "00-home.png"), full_page=True)

            nav = page.locator('[data-testid="stSidebarNav"] a')
            count = nav.count()
            captured = 1
            for index in range(count):
                link = nav.nth(index)
                label = (link.inner_text() or f"page-{index + 1}").strip()
                if label.lower() == "streamlit app":
                    continue
                href = link.get_attribute("href")
                if not href:
                    continue
                page.goto(urljoin(f"{URL}/", href), wait_until="domcontentloaded", timeout=60_000)
                wait_for_page_content(page)
                page.screenshot(
                    path=str(OUTPUT / f"{captured:02d}-{safe_name(label)}.png"),
                    full_page=True,
                )
                captured += 1
            browser.close()
        if captured < 7:
            raise RuntimeError(
                f"Only captured {captured} pages; expected the home page and six or more app pages."
            )
        print(f"Captured {captured} screenshots in {OUTPUT}")
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)


if __name__ == "__main__":
    main()
