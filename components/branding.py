import base64
from pathlib import Path

import streamlit as st


ROOT_DIR = Path(__file__).resolve().parents[1]
MI_LOGO_PATH = ROOT_DIR / "재정경제부mi.svg"
GOV_SYMBOL_CANDIDATES = [
    ROOT_DIR / "정부상징.png",
    Path(
        r"C:\Users\bosun\.cursor\projects\c-Users-bosun-Desktop-hr-navigator-webapp-starter\assets\c__Users_bosun_Desktop______hr_navigator_webapp_starter_____.png"
    ),
]


def _get_gov_symbol_path() -> str | None:
    for candidate in GOV_SYMBOL_CANDIDATES:
        if candidate.exists():
            return str(candidate)
    return None


def _image_to_data_uri(path: str) -> str:
    image_bytes = Path(path).read_bytes()
    encoded = base64.b64encode(image_bytes).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def render_home_title_with_symbol(title: str, caption: str | None = None) -> None:
    symbol_path = _get_gov_symbol_path()
    if not symbol_path:
        st.title(title)
        if caption:
            st.caption(caption)
        return

    symbol_data_uri = _image_to_data_uri(symbol_path)
    caption_html = f"<div class='home-caption'>{caption}</div>" if caption else ""
    st.markdown(
        f"""
        <style>
          .home-title-wrap {{
            display: flex;
            align-items: center;
            gap: 16px;
            margin-bottom: 2px;
          }}
          .home-title-symbol {{
            width: 56px;
            height: 56px;
            flex: 0 0 56px;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: visible;
          }}
          .home-title-symbol img {{
            width: 100%;
            height: 100%;
            object-fit: contain;
            display: block;
          }}
          .home-title-text {{
            margin: 0;
            font-size: 2.1rem;
            font-weight: 700;
            line-height: 1.2;
            color: #1f2937;
          }}
          .home-caption {{
            color: #6b7280;
            margin: 0 0 0 72px;
            font-size: 0.88rem;
          }}
        </style>
        <div class="home-title-wrap">
          <div class="home-title-symbol">
            <img src="{symbol_data_uri}" alt="정부상징" />
          </div>
          <h1 class="home-title-text">{title}</h1>
        </div>
        {caption_html}
        """,
        unsafe_allow_html=True,
    )


def render_fixed_footer_logo() -> None:
    if not MI_LOGO_PATH.exists():
        return

    svg_text = MI_LOGO_PATH.read_text(encoding="utf-8")
    encoded_svg = base64.b64encode(svg_text.encode("utf-8")).decode("ascii")

    st.markdown(
        f"""
        <style>
          .mof-footer-logo {{
            position: fixed;
            right: 20px;
            bottom: 16px;
            z-index: 9999;
            pointer-events: none;
            opacity: 0.95;
          }}
          .mof-footer-logo img {{
            width: 120px;
            height: auto;
          }}
        </style>
        <div class="mof-footer-logo">
          <img src="data:image/svg+xml;base64,{encoded_svg}" alt="재정경제부 MI" />
        </div>
        """,
        unsafe_allow_html=True,
    )
