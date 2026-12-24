"""Record a silent, captioned walkthrough of the Streamlit portfolio app.

Run from the repository root after installing requirements-app.txt, Playwright,
and the Chromium browser:
    python scripts/record_app_demo.py

The output is a WebM screen recording with on-screen captions; it has no narration.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urljoin, urlparse
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
URL = "http://127.0.0.1:8501"
OUTPUT = ROOT / "artifacts" / "demo"
VIDEO_TEMP = OUTPUT / ".video_tmp"
VIDEO_FILE = OUTPUT / "claim-denial-engine-walkthrough.webm"

CAPTIONS = {
    "Overview": (
        "Portfolio overview: a pre-submission claim review prototype built on synthetic "
        "CMS DE-SynPUF claims."
    ),
    "Risk queue": (
        "Risk queue: prioritize by expected financial loss, inspect drivers, and test "
        "corrective what-if actions."
    ),
    "Root causes": (
        "Root causes: compare denial volume with denied-dollar concentration and identify "
        "operational themes."
    ),
    "Model and drift": (
        "Model and drift: review chronological holdout performance, calibration, feature "
        "drivers, and drift."
    ),
    "ROI simulator": (
        "ROI simulator: make review capacity, review cost, and assumed fix rate explicit."
    ),
    "Appeal copilot": (
        "Appeal copilot: retrieve policy support, verify evidence, and abstain when facts "
        "are insufficient."
    ),
    "Ask the project": (
        "Ask the project: retrieve source-labelled answers from the repository documentation."
    ),
}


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


def show_caption(page, caption: str) -> None:
    page.evaluate(
        """(caption) => {
            let node = document.getElementById("demo-caption");
            if (!node) {
                node = document.createElement("div");
                node.id = "demo-caption";
                node.style.cssText = [
                    "position:fixed", "left:24px", "right:24px", "bottom:18px",
                    "z-index:2147483647", "padding:16px 22px", "border-radius:12px",
                    "background:rgba(12,20,34,.94)", "color:#fff",
                    "font:600 20px/1.35 Arial,sans-serif", "box-shadow:0 4px 24px #0005"
                ].join(";");
                document.body.appendChild(node);
            }
            node.textContent = caption;
            let note = document.getElementById("demo-disclaimer");
            if (!note) {
                note = document.createElement("div");
                note.id = "demo-disclaimer";
                note.style.cssText = [
                    "position:fixed", "top:12px", "right:18px",
                    "z-index:2147483647", "padding:8px 12px", "border-radius:8px",
                    "background:rgba(120,35,25,.94)", "color:#fff",
                    "font:600 12px Arial,sans-serif", "letter-spacing:.4px"
                ].join(";");
                note.textContent = "SYNTHETIC DATA • NOT VALIDATED FOR REAL-PAYER USE";
                document.body.appendChild(note);
            }
        }""",
        caption,
    )


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    if VIDEO_TEMP.exists():
        shutil.rmtree(VIDEO_TEMP)
    VIDEO_TEMP.mkdir(parents=True)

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
            context = browser.new_context(
                viewport={"width": 1600, "height": 900},
                record_video_dir=str(VIDEO_TEMP),
                record_video_size={"width": 1600, "height": 900},
            )
            page = context.new_page()
            video = page.video

            page.set_content(
                """<html><body style="margin:0;background:#101827;color:white;
                display:grid;place-items:center;font-family:Arial,sans-serif">
                <main style="text-align:center;max-width:1000px;padding:60px">
                <div style="font-size:18px;letter-spacing:4px;color:#9bb7d4">
                PORTFOLIO WALKTHROUGH</div>
                <h1 style="font-size:54px;margin:24px 0">Claim Denial Intelligence Engine</h1>
                <p style="font-size:26px;line-height:1.5">A pre-submission analytics prototype for
                claim-risk prioritization, explanations, root causes, ROI, and evidence-grounded
                appeal drafting.</p>
                <p style="font-size:18px;color:#ffcf9f;margin-top:40px">
                Synthetic CMS DE-SynPUF data • Simulated denial labels •
                Not production validated</p>
                </main></body></html>"""
            )
            page.wait_for_timeout(10_000)

            page.goto(URL, wait_until="domcontentloaded", timeout=60_000)
            page.get_by_text("Claims represented", exact=True).wait_for(timeout=60_000)
            show_caption(page, CAPTIONS["Overview"])
            page.wait_for_timeout(22_000)

            nav = page.locator('[data-testid="stSidebarNav"] a')
            pages = []
            for index in range(nav.count()):
                link = nav.nth(index)
                label = (link.inner_text() or f"Page {index + 1}").strip()
                href = link.get_attribute("href")
                if not href:
                    continue
                target = urljoin(f"{URL}/", href)
                if urlparse(target).path.rstrip("/") == "":
                    continue
                pages.append((label, target))

            if len(pages) < 6:
                raise RuntimeError(f"Found only {len(pages)} non-overview pages; expected six.")

            for label, target in pages:
                page.goto(target, wait_until="domcontentloaded", timeout=60_000)
                page.wait_for_timeout(1500)
                caption = CAPTIONS.get(
                    label,
                    f"{label}: explore the corresponding workflow " "and supporting evidence.",
                )
                show_caption(page, caption)
                page.wait_for_timeout(22_000)

            page.set_content(
                """<html><body style="margin:0;background:#101827;color:white;
                display:grid;place-items:center;font-family:Arial,sans-serif">
                <main style="text-align:center;max-width:1000px;padding:60px">
                <h1 style="font-size:48px">Engineering summary</h1>
                <p style="font-size:25px;line-height:1.5">84 automated tests passed in the verified
                CI run. Docker/API smoke test, DuckDB/dbt synthetic-fixture integration, and
                seven-page screenshot capture also passed.</p>
                <p style="font-size:18px;color:#ffcf9f">Model metrics reflect simulated labels,
                not real-payer performance. Independent adjudicated-claims validation
                is required.</p>
                </main></body></html>"""
            )
            page.wait_for_timeout(10_000)

            context.close()
            video.save_as(str(VIDEO_FILE))
            browser.close()

        if not VIDEO_FILE.exists() or VIDEO_FILE.stat().st_size < 50_000:
            raise RuntimeError("The walkthrough video was not created or is unexpectedly small.")
        print(f"Recorded silent walkthrough: {VIDEO_FILE} ({VIDEO_FILE.stat().st_size} bytes)")
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)
        if VIDEO_TEMP.exists():
            shutil.rmtree(VIDEO_TEMP)


if __name__ == "__main__":
    main()
