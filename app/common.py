"""Shared setup for every page: page config, data loading, provenance and honesty banner."""
# ruff: noqa: E501

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from src.app_support import data as D  # noqa: E402
from src.app_support.chatbot import render_chatbot  # noqa: E402
from src.serving.model_store import load_bundle  # noqa: E402

BANNER = (
    "Demo on synthetic data: denial labels and selected submission fields are simulated. "
    "Results demonstrate the workflow, not real-payer performance."
)


def setup(title: str, icon: str = "🩺") -> Path:
    """Call first on every page. Returns the data folder or stops with setup instructions."""
    st.set_page_config(page_title=f"{title} | Claim Denial Engine", page_icon=icon, layout="wide")
    st.title(title)
    st.caption(BANNER)
    d = D.data_dir()
    if not D.is_ready(d):
        st.error(
            f"No demo data found in '{d}'. Run python -m src.serving.make_demo_bundle "
            "(after training), or set APP_DATA_DIR."
        )
        st.stop()

    manifest = D.load_manifest(d)
    try:
        model = load_bundle(d / "model")
        with st.sidebar.expander("Data and model provenance", expanded=False):
            st.caption("Demo bundle metadata")
            st.write(f"Bundle created: {manifest.get('created', 'not recorded')}")
            st.write(f"Sample rows: {manifest.get('sample_rows', 'not recorded')}")
            st.write(f"Source feature rows: {manifest.get('source_rows', 'not recorded')}")
            st.write(f"Manifest model version: {manifest.get('model_version', 'not recorded')}")
            st.write(f"Loaded model fingerprint: {model.version}")
            st.write(f"Feature count: {len(model.features)}")
            st.write("Label provenance: simulated denial labels")
            st.write("Validation scope: synthetic-label chronological holdout only")
    except (FileNotFoundError, KeyError, ValueError) as exc:
        st.sidebar.warning(f"Model provenance unavailable: {exc}")

    render_chatbot()
    return d


@st.cache_data(show_spinner=False)
def sample(d: str):
    return D.load_sample(Path(d))


@st.cache_data(show_spinner=False)
def report_csv(d: str, relative: str):
    return D.load_csv(Path(d), relative)


@st.cache_resource(show_spinner=False)
def bundle(d: str):
    return load_bundle(Path(d) / "model")
