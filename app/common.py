"""Shared setup for every page: page config, data loading with caching, and the honesty banner."""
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
    "Demo on synthetic data: the denial labels are simulated and the numbers come from a monthly "
    "sample of claims, so they show how the method works, not how a real payer behaves."
)


def setup(title: str, icon: str = "🩺") -> Path:
    """Call first on every page. Returns the data folder, or stops with instructions if it is missing."""
    st.set_page_config(page_title=f"{title} | Claim Denial Engine", page_icon=icon, layout="wide")
    st.title(title)
    st.caption(BANNER)
    d = D.data_dir()
    if not D.is_ready(d):
        st.error(
            f"No demo data found in '{d}'. Run `python -m src.serving.make_demo_bundle` "
            "(after training), or set APP_DATA_DIR."
        )
        st.stop()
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
