"""Homepage pública NovaDrive Motors (spec 05). Não consulta o banco."""

from __future__ import annotations

import streamlit as st

from src.ui.estilos import css_home
from src.ui.home import html_home

LOGO_CLARO = "static/img/logo-horizontal-claro.png"
EMBLEMA_CLARO = "static/img/emblema-claro.png"


def render() -> None:
    st.logo(LOGO_CLARO, size="large", icon_image=EMBLEMA_CLARO)
    st.html(css_home())
    st.html(html_home())
