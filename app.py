from __future__ import annotations

import streamlit as st
import ezdxf
from ezdxf.explode import virtual_boundary_path_entities
from ezdxf.math import Vec3

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import math
import tempfile
import os
import time
import logging
import io
import html
from datetime import date

import httpx
from supabase import create_client
from supabase.lib.client_options import SyncClientOptions
from supabase_auth import SyncMemoryStorage

plt.rcParams.update(
    {
        "font.family": "serif",
        "font.serif": ["Times New Roman", "Times", "DejaVu Serif", "serif"],
    }
)

st.set_page_config(
    page_title="İnşaat Metraj & Yaklaşık Maliyet",
    layout="wide",
    page_icon="🏗️",
    initial_sidebar_state="expanded",
)

# --- Tasarım tokenları (file. marka — seçenek B: mint-gri katmanlar, üst accent şerit) ---
THEME = {
    "bg": "#f0f4f3",
    "surface": "#e4eeec",
    "surface_elevated": "#ffffff",
    "sidebar": "#e8f2f0",
    "text_primary": "#0f172a",
    "text_secondary": "#475569",
    "text_muted": "#64748b",
    "accent": "#0f766e",
    "accent_secondary": "#0d9488",
    "accent_contrast": "#0f172a",
    "border": "#c5d9d4",
    "success": "#047857",
    "error": "#b91c1c",
    "warning": "#b45309",
    "plot_bg": "#f0f4f3",
    "plot_line_mute": "#9cb4af",
    "plot_line_accent": "#0f766e",
}

# --- Yaklaşık maliyet / keşif (4734 KİK Madde 9, Yapım İşleri Uyg. Yön.) ---
# Kaynak: ÇŞB (Bayındırlık) 2025 Eylül güncel İnşaat Birim Fiyat Listesi.
# Birim fiyatlar yüklenici kârı + genel gider (%25) DÂHİL, KDV HARİÇ'tir; ayrıca %25 EKLENMEZ.
# Yaklaşık maliyet = Σ(Miktar × Birim Fiyat), KDV hariç (ihale yaklaşık maliyet bedeli).
BAYINDIRLIK_FIYAT_KAYNAGI = "ÇŞB (Bayındırlık) 2025 Eylül – İnşaat Birim Fiyat Listesi"
YAKLASIK_MALIYET_KDV_ORANI = 0.20  # Yapım işleri KDV (bilgi amaçlı; yaklaşık maliyete dahil değil)

BAYINDIRLIK_POZLARI: tuple[dict, ...] = (
    {"poz": "15.120.1101", "kategori": "Hafriyat", "tanim": "Makine ile her derinlik ve her genişlikte yumuşak ve sert toprak kazılması (Derin kazı)", "birim": "m³", "birim_fiyat": 64.01},
    {"poz": "15.150.1001", "kategori": "Betonarme", "tanim": "C 8/10 basınç dayanım sınıfında gri renkte normal hazır beton dökülmesi (beton nakli dahil) — grobeton", "birim": "m³", "birim_fiyat": 2811.70},
    {"poz": "15.150.1004", "kategori": "Betonarme", "tanim": "C 20/25 basınç dayanım sınıfında gri renkte normal hazır beton dökülmesi (beton nakli dahil)", "birim": "m³", "birim_fiyat": 3236.64},
    {"poz": "15.150.1005", "kategori": "Betonarme", "tanim": "C 25/30 basınç dayanım sınıfında gri renkte normal hazır beton dökülmesi (beton nakli dahil)", "birim": "m³", "birim_fiyat": 3369.45},
    {"poz": "15.150.1006", "kategori": "Betonarme", "tanim": "C 30/37 basınç dayanım sınıfında gri renkte normal hazır beton dökülmesi (beton nakli dahil)", "birim": "m³", "birim_fiyat": 3502.26},
    {"poz": "15.160.1003", "kategori": "Betonarme", "tanim": "Ø 8–12 mm nervürlü beton çelik çubuğu; kesilmesi, bükülmesi ve yerine konulması", "birim": "Ton", "birim_fiyat": 44286.24},
    {"poz": "15.160.1004", "kategori": "Betonarme", "tanim": "Ø 14–28 mm nervürlü beton çelik çubuğu; kesilmesi, bükülmesi ve yerine konulması", "birim": "Ton", "birim_fiyat": 42626.98},
    {"poz": "15.180.1003", "kategori": "Betonarme", "tanim": "Plywood ile düz yüzeyli betonarme kalıbı yapılması", "birim": "m²", "birim_fiyat": 957.59},
    {"poz": "15.220.1123", "kategori": "Duvar", "tanim": "175 mm düşey delikli tuğla ile duvar yapılması (W Sınıfı)", "birim": "m²", "birim_fiyat": 1026.88, "metraj_kurali": "duvar_alan"},
    {"poz": "15.230.1005", "kategori": "Duvar", "tanim": "17,5 cm taşıyıcı olmayan bimsbeton duvar blokları ile duvar yapılması", "birim": "m²", "birim_fiyat": 653.45, "metraj_kurali": "duvar_alan"},
    {"poz": "15.230.1006", "kategori": "Duvar", "tanim": "19 cm taşıyıcı olmayan bimsbeton duvar blokları ile duvar yapılması", "birim": "m²", "birim_fiyat": 687.34, "metraj_kurali": "duvar_alan"},
    {"poz": "15.275.1116", "kategori": "Sıva", "tanim": "250 kg çimento dozlu harç ile kaba sıva yapılması", "birim": "m²", "birim_fiyat": 413.69, "metraj_kurali": "ic_yuzey"},
    {"poz": "15.280.1013", "kategori": "Sıva", "tanim": "Makina alçısı ile duvarlara 20 mm tek kat alçı sıva yapılması", "birim": "m²", "birim_fiyat": 470.39, "metraj_kurali": "ic_yuzey"},
    {"poz": "15.280.1012", "kategori": "Sıva", "tanim": "Makina alçısı ile tavanlara 15 mm tek kat alçı sıva yapılması", "birim": "m²", "birim_fiyat": 436.43},
    {"poz": "15.280.1011", "kategori": "Sıva", "tanim": "Saten alçı kaplaması yapılması (ortalama 1 mm)", "birim": "m²", "birim_fiyat": 129.91, "metraj_kurali": "ic_yuzey"},
    {"poz": "15.250.1111", "kategori": "Şap", "tanim": "2,5 cm kalınlığında 400 kg çimento dozlu şap yapılması", "birim": "m²", "birim_fiyat": 420.68},
    {"poz": "15.200.1001", "kategori": "Yalıtım", "tanim": "Bodrum perdelerinde su/ısı yalıtımı üzerine HDPE drenaj levhası (150≤basınç<200 kN/m²)", "birim": "m²", "birim_fiyat": 102.68},
    {"poz": "15.341.1003", "kategori": "Yalıtım", "tanim": "8 cm EPS ile dıştan ısı yalıtımı ve ısı yalıtım sıvası (Mantolama)", "birim": "m²", "birim_fiyat": 977.73, "metraj_kurali": "dis_cephe"},
    {"poz": "15.341.3003", "kategori": "Yalıtım", "tanim": "8 cm taşyünü ile dıştan ısı yalıtımı ve ısı yalıtım sıvası (Mantolama)", "birim": "m²", "birim_fiyat": 1219.94, "metraj_kurali": "dis_cephe"},
    {"poz": "15.375.1003", "kategori": "Kaplama", "tanim": "(40×40 cm) I. kalite beyaz seramik yer karosu, 3 mm derz (karo yapıştırıcısı ile)", "birim": "m²", "birim_fiyat": 626.60},
    {"poz": "15.380.1005", "kategori": "Kaplama", "tanim": "(25×33 / 25×40 cm) I. kalite beyaz seramik duvar karosu, 3 mm derz", "birim": "m²", "birim_fiyat": 644.90, "metraj_kurali": "ic_yuzey"},
    {"poz": "15.385.1008", "kategori": "Kaplama", "tanim": "(60×60 cm) I. kalite beyaz sırlı porselen karo döşemesi, 3 mm derz", "birim": "m²", "birim_fiyat": 820.21},
    {"poz": "15.540.1517", "kategori": "Boya", "tanim": "Yeni sıva yüzeylere macun+astar, iki kat su bazlı silikonlu mat iç cephe boyası", "birim": "m²", "birim_fiyat": 348.18, "metraj_kurali": "ic_yuzey"},
    {"poz": "15.540.1601", "kategori": "Boya", "tanim": "Astar uygulanarak akrilik kopolimer emülsiyon esaslı dış cephe boyası", "birim": "m²", "birim_fiyat": 336.00, "metraj_kurali": "dis_cephe"},
)


def _css_vars_block() -> str:
    t = THEME
    return f"""
    :root {{
        --bg: {t["bg"]};
        --surface: {t["surface"]};
        --surface-elevated: {t["surface_elevated"]};
        --sidebar: {t["sidebar"]};
        --text-primary: {t["text_primary"]};
        --text-secondary: {t["text_secondary"]};
        --text-muted: {t["text_muted"]};
        --accent: {t["accent"]};
        --accent-secondary: {t["accent_secondary"]};
        --accent-contrast: {t["accent_contrast"]};
        --border: {t["border"]};
        --success: {t["success"]};
        --error: {t["error"]};
        --warning: {t["warning"]};
    }}"""


def inject_global_styles() -> None:
    t = THEME
    _login_soft_5 = ", ".join(["0px 4px 12px 0px rgba(0, 0, 0, 0.15)"] * 5)
    st.markdown(
        f"""
    <style>
    {_css_vars_block()}
    .stApp {{
        background-color: var(--bg);
        color: var(--text-primary);
        font-family: "Times New Roman", Times, serif !important;
        padding-top: env(safe-area-inset-top, 0px);
        padding-bottom: env(safe-area-inset-bottom, 0px);
        padding-left: env(safe-area-inset-left, 0px);
        padding-right: env(safe-area-inset-right, 0px);
    }}
    .stApp [data-baseweb="typo"],
    .stApp [data-baseweb="typo"] *,
    .stApp .stMarkdown,
    .stApp .stMarkdown * {{
        font-family: "Times New Roman", Times, serif !important;
    }}
    [data-testid="stSidebar"] {{
        background-color: var(--sidebar);
        border-right: 1px solid var(--border);
        box-shadow: 2px 0 24px rgba(15, 118, 110, 0.04);
    }}
    [data-testid="stSidebar"] .block-container {{
        padding-top: 1rem;
    }}
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] {{
        background-color: rgba(99, 176, 100, 1) !important;
        border-style: solid !important;
        border-width: 1px !important;
        border-color: rgba(0, 0, 0, 1) !important;
        color: #000000 !important;
        font-family: "Times New Roman", Times, serif !important;
    }}
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] span {{
        color: #000000 !important;
        font-family: "Times New Roman", Times, serif !important;
    }}
    [data-testid="stSidebar"] [data-testid="stFileUploader"] {{
        font-family: "Times New Roman", Times, serif !important;
    }}
    [data-testid="stSidebar"] [data-testid="stFileUploader"] small,
    [data-testid="stSidebar"] [data-testid="stFileUploader"] [data-testid="stFileUploaderFileName"],
    [data-testid="stSidebar"] [data-testid="stFileUploader"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] [data-testid="stFileUploader"] [data-testid="stMarkdownContainer"] p {{
        font-family: "Times New Roman", Times, serif !important;
        color: #000000 !important;
    }}
    [data-testid="stSidebar"] [data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"] {{
        background-color: rgba(99, 176, 100, 1) !important;
        border-style: solid !important;
        border-width: 1px !important;
        border-color: rgba(0, 0, 0, 1) !important;
        font-family: "Times New Roman", Times, serif !important;
        color: #000000 !important;
    }}
    [data-testid="stSidebar"] [data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"] * {{
        color: #000000 !important;
    }}
    [data-testid="stSidebar"] [data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"] p,
    [data-testid="stSidebar"] [data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"] small,
    [data-testid="stSidebar"] [data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"] button {{
        font-family: "Times New Roman", Times, serif !important;
    }}
    [data-testid="stSidebar"] [data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"] svg {{
        color: #000000 !important;
        fill: currentColor !important;
    }}
    [data-testid="stSidebar"] [data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"] button svg {{
        color: #dc2626 !important;
        fill: currentColor !important;
    }}
    [data-testid="stSidebar"] [data-testid="stFileUploader"] button {{
        font-family: "Times New Roman", Times, serif !important;
        color: #000000 !important;
    }}
    [data-testid="stSidebar"] [data-testid="stFileUploader"] svg {{
        color: #000000 !important;
        fill: currentColor !important;
    }}
    section[data-testid="stMain"] [data-testid="stMetric"] label,
    section[data-testid="stMain"] [data-testid="stMetric"] label p,
    section[data-testid="stMain"] [data-testid="stMetric"] [data-testid="stMetricLabel"],
    section[data-testid="stMain"] [data-testid="stMetric"] [data-testid="stMetricLabel"] p,
    section[data-testid="stMain"] [data-testid="stMetric"] [data-testid="stMarkdownContainer"] p {{
        font-family: "Times New Roman", Times, serif !important;
        color: #000000 !important;
    }}
    section[data-testid="stMain"] [data-testid="stMetric"] [data-testid="stMetricValue"],
    section[data-testid="stMain"] [data-testid="stMetric"] div[data-testid="stMetricValue"] {{
        background-color: rgba(99, 176, 100, 1) !important;
        font-family: "Times New Roman", Times, serif !important;
        color: #000000 !important;
    }}
    section[data-testid="stMain"] [data-testid="stDownloadButton"] button {{
        background-color: rgba(99, 176, 100, 1) !important;
        border-color: rgba(15, 23, 42, 0.14) !important;
        font-family: "Times New Roman", Times, serif !important;
        color: #000000 !important;
    }}
    section[data-testid="stMain"] [data-testid="stDownloadButton"] button svg {{
        color: #000000 !important;
        fill: currentColor !important;
    }}
    section[data-testid="stMain"] [data-testid="stDownloadButton"] [data-testid="stMarkdownContainer"],
    section[data-testid="stMain"] [data-testid="stDownloadButton"] [data-testid="stMarkdownContainer"] > div,
    section[data-testid="stMain"] [data-testid="stDownloadButton"] p {{
        font-family: "Times New Roman", Times, serif !important;
        color: #000000 !important;
        background-color: #ffffff !important;
    }}
    section[data-testid="stMain"] [data-testid="stImage"] {{
        background-color: rgba(99, 176, 100, 1) !important;
        padding: 0.5rem !important;
        border-radius: 10px !important;
        box-sizing: border-box !important;
    }}
    section[data-testid="stMain"] [data-testid="stImage"] img {{
        background-color: rgba(99, 176, 100, 1) !important;
        border-radius: 6px !important;
    }}
    section[data-testid="stMain"]:not(:has(h1.centered-title)) [data-testid="stElementContainer"]:has([data-testid="stTextInput"]) {{
        width: 100% !important;
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
    }}
    section[data-testid="stMain"]:not(:has(h1.centered-title)) [data-testid="stTextInput"] {{
        width: min(36rem, 100%) !important;
        max-width: 100% !important;
    }}
    section[data-testid="stMain"]:not(:has(h1.centered-title)) [data-testid="stTextInput"] div[data-baseweb="base-input"] {{
        width: 100% !important;
        margin-left: auto !important;
        margin-right: auto !important;
    }}
    .login-shell {{
        max-width: 28rem;
        margin: 0 auto;
        padding: 0 1rem;
    }}
    section[data-testid="stMain"]:has(h1.centered-title) div[data-testid="stVerticalBlock"] {{
        padding-bottom: calc(14rem + env(safe-area-inset-bottom, 0px));
    }}
    section[data-testid="stMain"]:has(h1.centered-title) [data-testid="column"] [data-testid="stVerticalBlock"] {{
        background-color: var(--surface) !important;
    }}
    section[data-testid="stMain"]:has(h1.centered-title) [data-testid="stHorizontalBlock"] > [data-testid="column"]:nth-child(2) {{
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
        width: 100% !important;
    }}
    section[data-testid="stMain"]:has(h1.centered-title) [data-testid="stHorizontalBlock"] > [data-testid="column"]:nth-child(2) [data-testid="stVerticalBlock"],
    section[data-testid="stMain"]:has(h1.centered-title) [data-testid="stHorizontalBlock"] > [data-testid="column"]:nth-child(2) > div > div.stVerticalBlock {{
        background-color: var(--surface) !important;
        border-style: solid !important;
        border-width: 1px !important;
        border-color: rgba(0, 0, 0, 1) !important;
        height: 279px !important;
        min-height: 279px !important;
        margin-top: 34px !important;
        margin-bottom: 34px !important;
        width: 100% !important;
        max-width: 36rem !important;
        margin-left: auto !important;
        margin-right: auto !important;
        align-items: center !important;
    }}
    section[data-testid="stMain"]:has(h1.centered-title) [data-testid="stElementContainer"]:has([data-testid="stTextInput"]) {{
        max-width: 555px !important;
        width: min(555px, 100%) !important;
        height: 50px !important;
        min-height: 50px !important;
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
        justify-content: center !important;
        margin-top: 4px !important;
        margin-bottom: 4px !important;
        margin-left: auto !important;
        margin-right: auto !important;
    }}
    section[data-testid="stMain"] .stMarkdown p:empty {{
        display: none !important;
        margin: 0 !important;
        padding: 0 !important;
        height: 0 !important;
        min-height: 0 !important;
        overflow: hidden;
    }}
    section[data-testid="stMain"]:has(h1.centered-title) [data-testid="stTextInput"] {{
        max-width: 555px;
        width: 100%;
        margin-left: auto;
        margin-right: auto;
        margin-top: 3px;
    }}
    section[data-testid="stMain"]:has(h1.centered-title) [data-testid="stTextInput"] label,
    section[data-testid="stMain"]:has(h1.centered-title) [data-testid="stTextInput"] label p {{
        padding-top: 0 !important;
        padding-bottom: 0 !important;
        margin-top: 0 !important;
        margin-bottom: 0 !important;
    }}
    section[data-testid="stMain"]:has(h1.centered-title) [data-testid="stTextInput"] div[data-baseweb="base-input"] {{
        width: 100% !important;
        max-width: min(555px, 100%) !important;
        margin-left: auto !important;
        margin-right: auto !important;
        background: unset !important;
        background-color: rgba(197, 217, 212, 1) !important;
        border-style: solid !important;
        border-width: 1px !important;
        border-color: rgba(255, 255, 255, 1) !important;
        border-image: none !important;
        box-shadow: {_login_soft_5} !important;
    }}
    section[data-testid="stMain"]:has(h1.centered-title) [data-testid="stTextInput"] input {{
        font-family: "Times New Roman", Times, serif !important;
        text-align: center !important;
        min-height: 46px !important;
        height: 46px !important;
        padding: 10px 20px 13px 20px !important;
        margin-left: auto !important;
        margin-right: auto !important;
        width: min(100%, 520px) !important;
        max-width: 100% !important;
        box-sizing: border-box !important;
        color: var(--success) !important;
        background: unset !important;
        background-color: rgba(197, 217, 212, 1) !important;
        border-style: solid !important;
        border-width: 1px !important;
        border-color: rgba(255, 255, 255, 1) !important;
        border-image: none !important;
        border-radius: 8px !important;
        box-shadow: {_login_soft_5} !important;
        overflow: visible !important;
    }}
    section[data-testid="stMain"]:has(h1.centered-title) [data-testid="stTextInput"] input::placeholder {{
        color: var(--text-muted) !important;
        opacity: 1 !important;
        text-align: center !important;
    }}
    section[data-testid="stMain"]:has(h1.centered-title) button[data-testid="stBaseButton-secondary"] {{
        max-width: 555px;
        width: 100%;
        min-height: 66px !important;
        margin-left: auto;
        margin-right: auto;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        background-color: #ffffff !important;
        border: 1px solid var(--border) !important;
        color: var(--accent) !important;
        font-family: "Times New Roman", Times, serif !important;
        font-weight: 600 !important;
        box-shadow: none !important;
    }}
    section[data-testid="stMain"]:has(h1.centered-title) button[data-testid="stBaseButton-secondary"]:hover {{
        border-color: var(--accent) !important;
        background-color: #f8fafc !important;
    }}
    section[data-testid="stMain"]:has(h1.centered-title) button[data-testid="stBaseButton-secondary"] [data-testid="stMarkdownContainer"],
    section[data-testid="stMain"]:has(h1.centered-title) button[data-testid="stBaseButton-secondary"] p {{
        font-family: "Times New Roman", Times, serif !important;
        text-align: center !important;
        width: 100% !important;
        margin: 0 !important;
        padding: 0 !important;
        color: var(--accent) !important;
        background-image: none !important;
        background-clip: border-box !important;
        -webkit-background-clip: border-box !important;
        min-height: unset !important;
        max-width: none !important;
        line-height: 1.3 !important;
    }}
    .centered-title {{
        font-family: "Times New Roman", Times, serif !important;
        display: grid;
        place-items: center;
        text-align: center;
        margin-top: clamp(1rem, 4vh, 2.5rem) !important;
        margin-bottom: 0.5rem !important;
        font-weight: 700;
        color: rgba(99, 176, 100, 1) !important;
        font-size: clamp(1.2rem, 2.8vw + 0.6rem, 1.85rem);
        line-height: 1.25;
        letter-spacing: -0.02em;
        background: unset !important;
        background-color: rgba(197, 217, 212, 1) !important;
        border-style: solid !important;
        border-width: 1px !important;
        border-color: rgba(255, 255, 255, 1) !important;
        border-image: none !important;
        box-shadow: {_login_soft_5} !important;
    }}
    .user-info-card {{
        padding: 1rem 1.1rem;
        background-color: var(--surface-elevated);
        border-radius: 14px;
        border: 1px solid var(--border);
        border-top: 3px solid var(--accent);
        margin-bottom: 1rem;
        box-shadow: 0 2px 14px rgba(15, 118, 110, 0.08);
    }}
    .user-name {{ color: var(--text-primary); font-weight: 600; font-size: 1.05rem; margin-bottom: 4px; }}
    .user-credits {{ color: var(--accent); font-weight: 600; font-size: 0.95rem; }}
    .footer-fixed-section {{
        position: fixed;
        left: 0;
        bottom: 0;
        width: 100%;
        background-color: var(--sidebar);
        padding: 12px 4% calc(12px + env(safe-area-inset-bottom, 0px)) 4%;
        border-top: 1px solid var(--border);
        z-index: 999;
        box-shadow: 0 -4px 20px rgba(15, 118, 110, 0.07);
    }}
    .copyright-text {{
        text-align: center;
        color: var(--text-muted);
        font-size: 0.7rem;
        margin-top: 8px;
    }}
    .page-footer-hr {{
        border: none;
        border-top: 1px solid var(--border);
        margin-top: 2.5rem;
    }}
    .page-footer-note {{
        text-align: center;
        color: var(--text-muted);
        font-size: 0.7rem;
        margin-bottom: max(4rem, env(safe-area-inset-bottom, 0px));
    }}
    .stButton > button {{
        min-height: 44px;
        border-radius: 10px;
        font-weight: 600;
    }}
    .stButton > button[kind="primary"] {{
        background-color: var(--surface-elevated) !important;
        border: 2px solid var(--accent) !important;
        color: var(--accent-contrast) !important;
        box-shadow: none !important;
    }}
    .stButton > button[kind="primary"]:hover {{
        border-color: var(--accent-secondary) !important;
        color: var(--accent) !important;
        background-color: var(--surface) !important;
    }}
    .stApp a:link, .stApp a:visited {{
        color: var(--accent);
    }}
    .stApp a:hover {{
        color: var(--accent-secondary);
    }}
    div[data-testid="stAlert"] {{
        border: 1px solid var(--border);
        border-radius: 14px;
        background-color: var(--surface-elevated);
        box-shadow: 0 2px 10px rgba(15, 118, 110, 0.06);
    }}
    div[data-testid="stAlert"] [data-baseweb="notification"] {{
        background-color: transparent !important;
        color: var(--text-primary) !important;
    }}
    [data-testid="stTable"] {{
        border: 1px solid var(--border);
        border-radius: 8px;
        overflow: hidden;
    }}
    @media (max-width: 768px) {{
        div[data-testid="stVerticalBlock"] > div {{ min-height: unset !important; }}
        .footer-fixed-section [data-testid="stHorizontalBlock"] {{
            flex-wrap: wrap !important;
        }}
        .footer-fixed-section [data-testid="column"] {{
            flex: 1 1 100% !important;
            width: 100% !important;
            min-width: unset !important;
        }}
    }}
    @media (max-width: 900px) {{
        section[data-testid="stMain"] [data-testid="stHorizontalBlock"] {{
            flex-wrap: wrap !important;
            gap: 0.75rem !important;
        }}
        section[data-testid="stMain"] [data-testid="stHorizontalBlock"] > [data-testid="column"] {{
            flex: 1 1 100% !important;
            width: 100% !important;
            min-width: unset !important;
        }}
    }}
    div[data-testid="stExpander"] details summary {{
        min-height: 44px;
        display: flex;
        align-items: center;
    }}
    /* Sadece üst panel sekmeleri (st.container key=metraj_root_tabs) */
    section[data-testid="stMain"] [class*="metraj_root_tabs"] [data-testid="stTabs"] {{
        background-color: #ffffff !important;
    }}
    section[data-testid="stMain"] [class*="metraj_root_tabs"] [data-testid="stTabs"] [role="tablist"] {{
        background-color: #ffffff !important;
        gap: 0 !important;
    }}
    section[data-testid="stMain"] [class*="metraj_root_tabs"] [data-testid="stTabs"] button[data-testid="stTab"] {{
        background-color: #ffffff !important;
        color: var(--text-secondary) !important;
        border-radius: 0 !important;
        border-bottom: 2px solid transparent !important;
        transition: background-color 0.2s ease, color 0.2s ease, border-color 0.2s ease;
    }}
    section[data-testid="stMain"] [class*="metraj_root_tabs"] [data-testid="stTabs"] button[data-testid="stTab"]:not(:last-child) {{
        border-right: 1px solid var(--border) !important;
    }}
    section[data-testid="stMain"] [class*="metraj_root_tabs"] [data-testid="stTabs"] button[data-testid="stTab"][aria-selected="false"] {{
        background-color: #ffffff !important;
        color: var(--text-secondary) !important;
    }}
    section[data-testid="stMain"] [class*="metraj_root_tabs"] [data-testid="stTabs"] button[data-testid="stTab"][aria-selected="true"] {{
        background-color: #ffffff !important;
        color: var(--accent) !important;
        font-weight: 600 !important;
        border-bottom: 2px solid var(--accent) !important;
    }}
    section[data-testid="stMain"] [class*="metraj_root_tabs"] [data-testid="stTabs"] button[data-testid="stTab"][aria-selected="false"]:hover,
    section[data-testid="stMain"] [class*="metraj_root_tabs"] [data-testid="stTabs"] button[data-testid="stTab"][aria-selected="false"]:focus-visible {{
        background-color: var(--surface) !important;
        color: var(--text-primary) !important;
    }}
    section[data-testid="stMain"] [class*="metraj_root_tabs"] [data-testid="stTabs"] button[data-testid="stTab"][aria-selected="true"]:hover,
    section[data-testid="stMain"] [class*="metraj_root_tabs"] [data-testid="stTabs"] button[data-testid="stTab"][aria-selected="true"]:focus-visible {{
        background-color: #ffffff !important;
        color: var(--accent) !important;
    }}
    section[data-testid="stMain"] [class*="metraj_root_tabs"] [data-testid="stTabs"] button[data-testid="stTab"][aria-selected="false"]:active {{
        background-color: var(--surface) !important;
    }}
    section[data-testid="stMain"] [class*="metraj_root_tabs"] [data-testid="stTabs"] button[data-testid="stTab"][aria-selected="true"]:active {{
        background-color: #ffffff !important;
        color: var(--accent) !important;
    }}
    </style>
    """,
        unsafe_allow_html=True,
    )


_DXF_DIM_TYPES = frozenset({"DIMENSION", "ARC_DIMENSION", "LARGE_RADIAL_DIMENSION"})
_PREVIEW_FLATTEN = 0.02


def _expand_msp_entity(entity, depth: int = 0):
    """INSERT / MINSERT içeriğini model uzayına taşır; bozuk blokta yerleşim işareti için INSERT bırakır."""
    if depth > 48:
        return
    if entity.dxftype() == "INSERT":
        if getattr(entity, "mcount", 1) > 1:
            try:
                for sub in entity.multi_insert():
                    yield from _expand_msp_entity(sub, depth + 1)
                return
            except Exception:
                pass
        try:
            any_child = False
            for ve in entity.virtual_entities():
                any_child = True
                yield from _expand_msp_entity(ve, depth + 1)
            if not any_child:
                yield entity
        except Exception:
            yield entity
    else:
        yield entity


def _iter_flat_msp(msp):
    for entity in msp:
        yield from _expand_msp_entity(entity, 0)


def dxf_figure_from_modelspace(msp, hedef_katman: str):
    """DXF modelspace önizlemesi (genişletilmiş entity desteği) ve hedef katman uzunluğu."""
    fig, ax = plt.subplots(
        figsize=(12.5, 9.0),
        dpi=160,
        facecolor=THEME["plot_bg"],
        layout="none",
    )
    ax.set_facecolor(THEME["plot_bg"])
    total_length = 0.0
    layers_seen: set[str] = set()
    mute = THEME["plot_line_mute"]
    accent = THEME["plot_line_accent"]
    hedef_u = (hedef_katman or "").strip().upper()

    def style_for(layer_name: str) -> tuple[str, float, bool]:
        is_target = bool(hedef_u) and (hedef_u in layer_name)
        if is_target:
            return accent, 2.85, True
        return mute, 1.05, False

    def plot_linestring(xs: list[float], ys: list[float], color: str, lw: float) -> None:
        if len(xs) < 2:
            return
        ax.plot(
            xs,
            ys,
            color=color,
            lw=lw,
            solid_capstyle="round",
            solid_joinstyle="round",
            antialiased=True,
        )

    def chord_length_sum(xs: list[float], ys: list[float], is_target: bool) -> float:
        if not is_target or len(xs) < 2:
            return 0.0
        s = 0.0
        for i in range(len(xs) - 1):
            s += math.hypot(xs[i + 1] - xs[i], ys[i + 1] - ys[i])
        return s

    def draw_one(entity, depth: int = 0) -> float:
        if depth > 64:
            return 0.0
        try:
            layer = getattr(entity.dxf, "layer", "").upper()
            if layer:
                layers_seen.add(layer)
            color, lw, is_target = style_for(layer)
            dt = entity.dxftype()

            if dt in _DXF_DIM_TYPES:
                acc = 0.0
                for ve in entity.virtual_entities():
                    acc += draw_one(ve, depth + 1)
                return acc

            if dt == "HATCH":
                acc = 0.0
                for path_group in virtual_boundary_path_entities(entity):
                    for ve in path_group:
                        acc += draw_one(ve, depth + 1)
                return acc

            if dt == "LINE":
                s, e = entity.dxf.start, entity.dxf.end
                xs = [float(s[0]), float(e[0])]
                ys = [float(s[1]), float(e[1])]
                plot_linestring(xs, ys, color, lw)
                return chord_length_sum(xs, ys, is_target)

            if dt == "LWPOLYLINE":
                if getattr(entity, "has_arc", False):
                    acc = 0.0
                    for ve in entity.virtual_entities():
                        acc += draw_one(ve, depth + 1)
                    return acc
                pts = list(entity.vertices_in_wcs())
                if len(pts) < 2:
                    return 0.0
                xs = [float(p.x) for p in pts]
                ys = [float(p.y) for p in pts]
                if entity.closed:
                    xs.append(xs[0])
                    ys.append(ys[0])
                plot_linestring(xs, ys, color, lw)
                return chord_length_sum(xs, ys, is_target)

            if dt == "POLYLINE":
                if getattr(entity, "is_polygon_mesh", False) and entity.is_polygon_mesh:
                    return 0.0
                if getattr(entity, "is_poly_face_mesh", False) and entity.is_poly_face_mesh:
                    return 0.0
                if getattr(entity, "has_arc", False):
                    acc = 0.0
                    for ve in entity.virtual_entities():
                        acc += draw_one(ve, depth + 1)
                    return acc
                try:
                    pts = list(entity.points_in_wcs())
                except (AttributeError, TypeError):
                    pts = list(entity.points())
                if len(pts) < 2:
                    return 0.0
                xs = [float(p.x) for p in pts]
                ys = [float(p.y) for p in pts]
                if getattr(entity, "is_closed", False) and entity.is_closed:
                    xs.append(xs[0])
                    ys.append(ys[0])
                plot_linestring(xs, ys, color, lw)
                return chord_length_sum(xs, ys, is_target)

            if dt == "ARC":
                pts = list(entity.flattening(_PREVIEW_FLATTEN))
                if len(pts) < 2:
                    return 0.0
                xs = [float(p.x) for p in pts]
                ys = [float(p.y) for p in pts]
                plot_linestring(xs, ys, color, lw)
                return chord_length_sum(xs, ys, is_target)

            if dt == "CIRCLE":
                pts = list(entity.flattening(_PREVIEW_FLATTEN))
                if len(pts) < 2:
                    return 0.0
                xs = [float(p.x) for p in pts]
                ys = [float(p.y) for p in pts]
                plot_linestring(xs, ys, color, lw)
                if is_target:
                    return 2.0 * math.pi * abs(float(entity.dxf.radius))
                return 0.0

            if dt == "ELLIPSE":
                pts = list(entity.flattening(_PREVIEW_FLATTEN))
                if len(pts) < 2:
                    return 0.0
                xs = [float(p.x) for p in pts]
                ys = [float(p.y) for p in pts]
                plot_linestring(xs, ys, color, lw)
                return chord_length_sum(xs, ys, is_target)

            if dt in ("SPLINE", "HELIX"):
                pts = list(entity.flattening(distance=_PREVIEW_FLATTEN))
                if len(pts) < 2:
                    return 0.0
                xs = [float(p.x) for p in pts]
                ys = [float(p.y) for p in pts]
                plot_linestring(xs, ys, color, lw)
                return chord_length_sum(xs, ys, is_target)

            if dt == "INSERT":
                ins = entity.dxf.insert
                ocs = entity.ocs()
                p = ocs.to_wcs(Vec3(ins))
                sx = abs(float(getattr(entity.dxf, "xscale", 1) or 1.0))
                sy = abs(float(getattr(entity.dxf, "yscale", 1) or 1.0))
                r = max(0.08 * (sx + sy), 0.05)
                lw_m = max(lw, 1.3)
                plot_linestring([p.x - r, p.x + r], [p.y, p.y], color, lw_m)
                plot_linestring([p.x, p.x], [p.y - r, p.y + r], color, lw_m)
                return 0.0

            if dt == "POINT":
                loc = entity.dxf.location
                ax.plot(float(loc[0]), float(loc[1]), marker=".", ms=3, color=color)
                return 0.0

            if dt in ("TEXT", "ATTRIB"):
                ins = entity.dxf.insert
                ax.plot(float(ins[0]), float(ins[1]), marker=",", ms=2, color=color)
                return 0.0

            if dt == "MTEXT":
                ins = entity.dxf.insert
                ax.plot(float(ins[0]), float(ins[1]), marker=",", ms=2, color=color)
                return 0.0

        except Exception:
            return 0.0
        return 0.0

    for ent in _iter_flat_msp(msp):
        total_length += draw_one(ent, 0)

    ax.set_aspect("equal", adjustable="datalim")
    ax.axis("off")
    if ax.lines or ax.collections:
        ax.relim(visible_only=False)
        ax.autoscale_view(tight=True)
        xmin, xmax = ax.get_xlim()
        ymin, ymax = ax.get_ylim()
        dx = xmax - xmin
        dy = ymax - ymin
        span = max(dx, dy, 1e-9)
        pad = span * 0.035
        ax.set_xlim(xmin - pad, xmax + pad)
        ax.set_ylim(ymin - pad, ymax + pad)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.canvas.draw()
    return fig, ax, total_length, sorted(layers_seen)


def excel_rows_duvar(total_length: float, birim: str, kat_yuksekligi: float) -> tuple[list, float, float]:
    birim_carpani = {"mm": 1000.0, "cm": 100.0, "m": 1.0}.get(birim, 100.0)
    aks_uzunluk = (total_length / 2.0) / birim_carpani
    toplam_alan = aks_uzunluk * kat_yuksekligi
    return [
        {"Kalem": "Aks Uzunluğu", "Değer": round(aks_uzunluk, 2), "Birim": "m"},
        {"Kalem": "Toplam Alan", "Değer": round(toplam_alan, 2), "Birim": "m²"},
        {"Kalem": "Kat Yüksekliği", "Değer": kat_yuksekligi, "Birim": "m"},
    ], aks_uzunluk, toplam_alan


def build_excel_bytes(excel_data: list) -> bytes:
    output_df = pd.DataFrame(excel_data)
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
        output_df.to_excel(writer, index=False, sheet_name="Metraj Sonuclari")
    return buffer.getvalue()


def _format_tl(x: float) -> str:
    """Sayıyı Türkçe para biçiminde döndürür: 1.234.567,89"""
    try:
        s = f"{float(x):,.2f}"
    except (TypeError, ValueError):
        return "0,00"
    return s.replace(",", "\u00a0").replace(".", ",").replace("\u00a0", ".")


# Keşif / yaklaşık maliyet tablosu sütun adları.
POZ_COL_SIRA = "Sıra"
POZ_COL_KATEGORI = "Kategori"
POZ_COL_POZ = "Poz No"
POZ_COL_TANIM = "İş Kalemi (Tanım)"
POZ_COL_BIRIM = "Birim"
POZ_COL_FIYAT = "Birim Fiyat (₺)"
POZ_COL_MIKTAR = "Miktar"
POZ_COL_TUTAR = "Tutar (₺)"


def _poz_lookup() -> dict[str, dict]:
    return {p["poz"]: p for p in BAYINDIRLIK_POZLARI}


def _enrich_kesif_df(df: pd.DataFrame) -> pd.DataFrame:
    """data_editor dönüşünde kaybolabilen Kategori/Sıra sütunlarını poz no ile geri yükler."""
    out = df.copy()
    lookup = _poz_lookup()
    if POZ_COL_KATEGORI not in out.columns:
        out[POZ_COL_KATEGORI] = out[POZ_COL_POZ].map(lambda p: lookup.get(str(p), {}).get("kategori", ""))
    if POZ_COL_SIRA not in out.columns:
        out[POZ_COL_SIRA] = list(range(1, len(out) + 1))
    return out


def _kesif_parametreleri() -> dict[str, float]:
    return {
        "ic_yuzey_katsayi": float(st.session_state.get("kesif_ic_yuzey_katsayi", 2.0)),
        "dis_cephe_oran": float(st.session_state.get("kesif_dis_cephe_oran", 0.5)),
    }


def _metraj_miktari(kural: str | None, metrics: dict, params: dict[str, float]) -> float | None:
    """DXF metriklerinden poz metraj kuralına göre miktar üretir."""
    if not kural or not metrics:
        return None
    alan = float(metrics.get("toplam_alan_m2", 0.0))
    if alan <= 0.0:
        return None
    if kural == "duvar_alan":
        return round(alan, 2)
    if kural == "ic_yuzey":
        return round(alan * params["ic_yuzey_katsayi"], 2)
    if kural == "dis_cephe":
        return round(alan * params["dis_cephe_oran"], 2)
    return None


def _bos_poz_tablosu() -> pd.DataFrame:
    rows: list[dict] = []
    for i, p in enumerate(BAYINDIRLIK_POZLARI, start=1):
        rows.append(
            {
                POZ_COL_SIRA: i,
                POZ_COL_KATEGORI: p["kategori"],
                POZ_COL_POZ: p["poz"],
                POZ_COL_TANIM: p["tanim"],
                POZ_COL_BIRIM: p["birim"],
                POZ_COL_FIYAT: float(p["birim_fiyat"]),
                POZ_COL_MIKTAR: 0.0,
                POZ_COL_TUTAR: 0.0,
            }
        )
    return pd.DataFrame(rows)


def dxf_metrajini_kesfe_aktar(metrics: dict) -> pd.DataFrame:
    """DXF duvar metrajını ilgili pozların miktar sütununa yazar (mevcut satırlar korunur)."""
    params = _kesif_parametreleri()
    df = st.session_state.get("is_kalemleri_df")
    if not isinstance(df, pd.DataFrame) or df.empty:
        df = _bos_poz_tablosu()
    else:
        df = df.copy()

    poz_to_idx = {str(row[POZ_COL_POZ]): idx for idx, row in df.iterrows()}
    for p in BAYINDIRLIK_POZLARI:
        kural = p.get("metraj_kurali")
        if not kural:
            continue
        miktar = _metraj_miktari(kural, metrics, params)
        if miktar is None:
            continue
        idx = poz_to_idx.get(p["poz"])
        if idx is not None:
            df.at[idx, POZ_COL_MIKTAR] = miktar

    df[POZ_COL_TUTAR] = (
        pd.to_numeric(df[POZ_COL_MIKTAR], errors="coerce").fillna(0.0)
        * pd.to_numeric(df[POZ_COL_FIYAT], errors="coerce").fillna(0.0)
    ).round(2)
    return df


def kategori_ozeti_df(kesif_df: pd.DataFrame) -> pd.DataFrame:
    """Kategori bazında keşif tutar özeti."""
    tmp = kesif_df.copy()
    tmp[POZ_COL_TUTAR] = pd.to_numeric(tmp[POZ_COL_TUTAR], errors="coerce").fillna(0.0)
    ozet = (
        tmp.groupby(POZ_COL_KATEGORI, as_index=False)[POZ_COL_TUTAR]
        .sum()
        .rename(columns={POZ_COL_TUTAR: "Tutar (₺)"})
    )
    ozet = ozet.sort_values("Tutar (₺)", ascending=False)
    return ozet


def hesapla_yaklasik_maliyet(kesif_df: pd.DataFrame, kdv_orani: float = YAKLASIK_MALIYET_KDV_ORANI) -> dict[str, float]:
    """4734 KİK uyarınca yaklaşık maliyet = keşif toplamı (KDV hariç)."""
    kesif_toplam = float(
        pd.to_numeric(kesif_df[POZ_COL_TUTAR], errors="coerce").fillna(0.0).sum()
    )
    kdv_tutar = round(kesif_toplam * kdv_orani, 2)
    return {
        "kesif_toplam_kdv_haric": round(kesif_toplam, 2),
        "kdv_orani": kdv_orani,
        "kdv_tutar": kdv_tutar,
        "genel_toplam_kdv_dahil": round(kesif_toplam + kdv_tutar, 2),
    }


def build_yaklasik_maliyet_excel(
    kesif_df: pd.DataFrame,
    ozet: dict[str, float],
    kategori_df: pd.DataFrame,
) -> bytes:
    """İhale yaklaşık maliyet cetveli: Özet + Kategori + Keşif sayfaları."""
    buffer = io.BytesIO()
    proje = str(st.session_state.get("proje_adi", "") or "—")
    idare = str(st.session_state.get("idare_adi", "") or "—")
    kesif_tarihi = str(st.session_state.get("kesif_tarihi", "") or "—")

    with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
        wb = writer.book
        hdr = wb.add_format({"bold": True, "bg_color": "#0f766e", "font_color": "#ffffff"})
        money = wb.add_format({"num_format": "#,##0.00"})
        bold = wb.add_format({"bold": True})

        # --- Özet sayfası ---
        ws = wb.add_worksheet("Yaklasik_Maliyet_Ozeti")
        writer.sheets["Yaklasik_Maliyet_Ozeti"] = ws
        ws.write(0, 0, "YAKLAŞIK MALİYET HESAP CETVELİ", bold)
        ws.write(2, 0, "Proje Adı")
        ws.write(2, 1, proje)
        ws.write(3, 0, "İdare")
        ws.write(3, 1, idare)
        ws.write(4, 0, "Keşif Tarihi")
        ws.write(4, 1, kesif_tarihi)
        ws.write(5, 0, "Birim Fiyat Kaynağı")
        ws.write(5, 1, BAYINDIRLIK_FIYAT_KAYNAGI)
        ws.write(7, 0, "Kategori")
        ws.write(7, 1, "Tutar (₺)", hdr)
        row = 8
        for _, r in kategori_df.iterrows():
            ws.write(row, 0, r["Kategori"])
            ws.write_number(row, 1, float(r["Tutar (₺)"]), money)
            row += 1
        row += 1
        ws.write(row, 0, "YAKLAŞIK MALİYET (KDV hariç)", bold)
        ws.write_number(row, 1, ozet["kesif_toplam_kdv_haric"], money)
        row += 1
        ws.write(row, 0, f"KDV (%{int(ozet['kdv_orani'] * 100)}) — bilgi amaçlı")
        ws.write_number(row, 1, ozet["kdv_tutar"], money)
        row += 1
        ws.write(row, 0, "Genel Toplam (KDV dahil) — bilgi amaçlı", bold)
        ws.write_number(row, 1, ozet["genel_toplam_kdv_dahil"], money)
        row += 2
        ws.write(
            row,
            0,
            "Not: ÇŞB birim fiyatları yüklenici kârı + genel gider dahildir; ayrıca %25 eklenmez. "
            "Yaklaşık maliyet 4734 KİK Madde 9 uyarınca KDV hariçtir.",
        )

        kategori_df.to_excel(writer, index=False, sheet_name="Kategori_Ozeti")
        export_kesif = kesif_df.copy()
        export_kesif = export_kesif[
            pd.to_numeric(export_kesif[POZ_COL_MIKTAR], errors="coerce").fillna(0.0) > 0
        ]
        if export_kesif.empty:
            export_kesif = kesif_df
        export_kesif.to_excel(writer, index=False, sheet_name="Kesif")

    return buffer.getvalue()


def render_yaklasik_maliyet_paneli() -> None:
    """Yapı işleri keşif tablosu + yaklaşık maliyet özeti (4734 KİK uyumlu)."""
    st.markdown("### 📋 Keşif ve Yaklaşık Maliyet")
    st.caption(
        f"**Birim fiyat kaynağı:** {BAYINDIRLIK_FIYAT_KAYNAGI}. "
        "Fiyatlar yüklenici kârı + genel gider **dahil**, KDV **hariç**tir (ayrıca %25 eklenmez). "
        "Yaklaşık maliyet = Σ(Miktar × Birim Fiyat), **KDV hariç** (4734 KİK Md. 9)."
    )

    metrics = st.session_state.get("dxf_last_metrics")
    params = _kesif_parametreleri()

    col_a, col_b = st.columns([3, 1])
    with col_a:
        if metrics:
            st.info(
                f"**DXF metrajı:** Aks uzunluğu **{float(metrics.get('aks_uzunluk_m', 0)):.2f} m**, "
                f"duvar alanı **{float(metrics.get('toplam_alan_m2', 0)):.2f} m²**. "
                f"İç yüzey katsayısı **{params['ic_yuzey_katsayi']:.1f}**, "
                f"dış cephe oranı **{params['dis_cephe_oran']:.0%}**."
            )
        else:
            st.warning(
                "DXF analizi henüz yapılmadı. **DUVAR** sekmesinden analiz başlatın; ardından "
                "«DXF metrajını keşfe aktar» ile duvar/sıva/boya poz miktarları otomatik dolar."
            )
    with col_b:
        if metrics and st.button("📥 DXF metrajını keşfe aktar", type="primary", width="stretch"):
            st.session_state["is_kalemleri_df"] = dxf_metrajini_kesfe_aktar(metrics)
            st.success("DXF metrajı keşif tablosuna aktarıldı.")
            st.rerun()

    poz_imzasi = tuple(p["poz"] for p in BAYINDIRLIK_POZLARI)
    if (
        st.session_state.get("_poz_imzasi") != poz_imzasi
        or "is_kalemleri_df" not in st.session_state
    ):
        st.session_state["is_kalemleri_df"] = _bos_poz_tablosu()
        st.session_state["_poz_imzasi"] = poz_imzasi

    df = st.session_state["is_kalemleri_df"].copy()
    df[POZ_COL_MIKTAR] = pd.to_numeric(df[POZ_COL_MIKTAR], errors="coerce").fillna(0.0)
    df[POZ_COL_TUTAR] = (df[POZ_COL_MIKTAR] * df[POZ_COL_FIYAT]).round(2)

    tab_kesif, tab_ozet = st.tabs(["Keşif Tablosu", "Yaklaşık Maliyet Özeti"])

    with tab_kesif:
        edited = st.data_editor(
            df,
            width="stretch",
            hide_index=True,
            num_rows="fixed",
            key="is_kalemleri_editor",
            column_config={
                POZ_COL_SIRA: st.column_config.NumberColumn(POZ_COL_SIRA, disabled=True, width="small"),
                POZ_COL_KATEGORI: st.column_config.TextColumn(POZ_COL_KATEGORI, disabled=True, width="small"),
                POZ_COL_POZ: st.column_config.TextColumn(POZ_COL_POZ, disabled=True, width="small"),
                POZ_COL_TANIM: st.column_config.TextColumn(POZ_COL_TANIM, disabled=True, width="large"),
                POZ_COL_BIRIM: st.column_config.TextColumn(POZ_COL_BIRIM, disabled=True, width="small"),
                POZ_COL_FIYAT: st.column_config.NumberColumn(POZ_COL_FIYAT, disabled=True, format="%.2f"),
                POZ_COL_MIKTAR: st.column_config.NumberColumn(
                    POZ_COL_MIKTAR, min_value=0.0, step=1.0, format="%.2f",
                    help="Keşif miktarı (poz birimine göre).",
                ),
                POZ_COL_TUTAR: st.column_config.NumberColumn(POZ_COL_TUTAR, disabled=True, format="%.2f"),
            },
        )
        edited_df = _enrich_kesif_df(pd.DataFrame(edited))
        edited_df[POZ_COL_MIKTAR] = pd.to_numeric(edited_df[POZ_COL_MIKTAR], errors="coerce").fillna(0.0)
        edited_df[POZ_COL_TUTAR] = (edited_df[POZ_COL_MIKTAR] * edited_df[POZ_COL_FIYAT]).round(2)
        miktar_degisti = not edited_df[POZ_COL_MIKTAR].round(6).equals(df[POZ_COL_MIKTAR].round(6))
        st.session_state["is_kalemleri_df"] = edited_df
        if miktar_degisti:
            st.rerun()

    with tab_ozet:
        kesif_df = _enrich_kesif_df(st.session_state["is_kalemleri_df"])
        ozet = hesapla_yaklasik_maliyet(kesif_df)
        kat_df = kategori_ozeti_df(kesif_df)

        st.markdown("#### Kategori Özeti")
        st.dataframe(kat_df, width="stretch", hide_index=True)

        st.divider()
        st.markdown("#### Yaklaşık Maliyet Hesap Cetveli")
        c1, c2, c3 = st.columns(3)
        c1.metric(
            "Yaklaşık Maliyet (KDV hariç)",
            f"{_format_tl(ozet['kesif_toplam_kdv_haric'])} ₺",
            help="4734 KİK Md. 9 — ihale yaklaşık maliyet bedeli",
        )
        c2.metric(
            f"KDV (%{int(ozet['kdv_orani'] * 100)}) — bilgi",
            f"{_format_tl(ozet['kdv_tutar'])} ₺",
        )
        c3.metric(
            "Genel Toplam (KDV dahil) — bilgi",
            f"{_format_tl(ozet['genel_toplam_kdv_dahil'])} ₺",
        )
        st.caption(
            "İhale dokümanında yaklaşık maliyet **KDV hariç** gösterilir; KDV ayrı satırda bilgi amaçlıdır."
        )

    kesif_df = _enrich_kesif_df(st.session_state["is_kalemleri_df"])
    ozet = hesapla_yaklasik_maliyet(kesif_df)
    kat_df = kategori_ozeti_df(kesif_df)

    st.download_button(
        label="📥 Yaklaşık Maliyet Cetveli (Excel)",
        data=build_yaklasik_maliyet_excel(kesif_df, ozet, kat_df),
        file_name=f"yaklasik_maliyet_{int(time.time())}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        width="stretch",
    )


def render_analysis_results(
    fig,
    total_length: float,
    birim: str,
    kat_yuksekligi: float,
    hedef_katman: str = "",
    layer_hints: list[str] | None = None,
) -> dict[str, float]:
    """Referans düzen: sol önizleme, sağ Aks uzunluğu / Toplam alan ve Excel indirme.

    Eşleşen geometri bulunamadığında (``total_length <= 0``) yalnızca uyarı ve
    ücretsiz önizleme gösterilir; sıfır değerli metrik/indirme üretilmez. Kredi
    düşme kararı çağıran tarafa aittir (bkz. DUVAR sekmesi buton akışı).
    """
    if total_length <= 0.0:
        st.warning(
            f"**{hedef_katman or 'DUVAR'}** ile eşleşen çizgi / yay / spline bulunamadı; "
            "analiz hakkınız **düşülmedi**. Kenar çubuğundaki **Duvar Katmanı** değerini "
            "dosyanızdaki katman adıyla aynı (veya onu içeren) olacak şekilde güncelleyip tekrar deneyin."
        )
        if layer_hints:
            tail = ", ".join(layer_hints[:40])
            if len(layer_hints) > 40:
                tail += " …"
            st.caption(f"Dosyada görülen katman örnekleri: {tail}")
        col_left, _ = st.columns([2, 1])
        with col_left:
            st.pyplot(fig, clear_figure=False)
        return {"aks_uzunluk_m": 0.0, "toplam_alan_m2": 0.0}

    excel_data, aks_uzunluk, toplam_alan = excel_rows_duvar(
        total_length, birim, kat_yuksekligi
    )
    col_left, col_right = st.columns([2, 1])
    with col_left:
        st.pyplot(fig, clear_figure=False)
    with col_right:
        st.metric("Aks Uzunluğu", f"{aks_uzunluk:.2f} m")
        st.metric("Toplam Alan", f"{toplam_alan:.2f} m²")
        if excel_data:
            st.download_button(
                label="📊 Analizi Excel Olarak İndir",
                data=build_excel_bytes(excel_data),
                file_name=f"metraj_analizi_{int(time.time())}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                width="stretch",
            )
    return {"aks_uzunluk_m": float(aks_uzunluk), "toplam_alan_m2": float(toplam_alan)}


def _set_dxf_outcome(outcome: dict) -> None:
    """Analiz sonucunu oturuma yazar; önceki figürü sızıntı olmadan kapatır."""
    prev = st.session_state.get("dxf_outcome")
    if (
        isinstance(prev, dict)
        and prev.get("fig") is not None
        and prev.get("fig") is not outcome.get("fig")
    ):
        try:
            plt.close(prev["fig"])
        except Exception:
            pass
    st.session_state["dxf_outcome"] = outcome


def _clear_dxf_outcome() -> None:
    prev = st.session_state.pop("dxf_outcome", None)
    if isinstance(prev, dict) and prev.get("fig") is not None:
        try:
            plt.close(prev["fig"])
        except Exception:
            pass
    st.session_state.pop("dxf_last_metrics", None)


def render_dxf_outcome() -> None:
    """Son analiz sonucunu (hata / eşleşme yok / başarı) yeniden çizimlerde de gösterir.

    Sonucun oturumda saklanması sayesinde kredi düşümünden sonra ``st.rerun`` ile
    kenar çubuğu güncellenirken analiz çıktısı ekranda kalır.
    """
    outcome = st.session_state.get("dxf_outcome")
    if not isinstance(outcome, dict):
        return
    kind = outcome.get("kind")
    if kind == "error":
        st.error(outcome.get("message", "Bilinmeyen bir hata oluştu."))
        return
    fig = outcome.get("fig")
    if fig is None:
        return
    metrics = render_analysis_results(
        fig,
        float(outcome.get("total_length", 0.0)),
        outcome.get("birim", "cm"),
        float(outcome.get("kat", 2.85)),
        outcome.get("hedef", ""),
        outcome.get("layer_hints"),
    )
    if kind == "ok":
        st.session_state["dxf_last_metrics"] = metrics


class DxfAnalizHatasi(Exception):
    """Kullanıcıya doğrudan gösterilebilecek, anlaşılır DXF analiz hatası."""


def dogrula_yuklenen_dosya(dosya_adi: str, veri: bytes) -> None:
    """Analize başlamadan önce yüklenen dosyayı doğrular (kredi düşülmeden).

    Geçersiz durumda kullanıcıya gösterilebilecek ``DxfAnalizHatasi`` fırlatır.
    """
    if not veri:
        raise DxfAnalizHatasi(
            "Yüklenen dosya boş görünüyor. Lütfen geçerli bir **.dxf** dosyası seçin."
        )
    ad = (dosya_adi or "").strip().lower()
    if ad.endswith(".dwg"):
        raise DxfAnalizHatasi(
            "**DWG** dosyaları doğrudan desteklenmez. CAD programınızdan çizimi "
            "**DXF** olarak dışa aktarıp yükleyin."
        )
    # Uzantı boş olabilir (bazı iOS/Safari yüklemeleri); yalnızca bilinen yanlış
    # uzantıları reddet, .dxf veya uzantısızları içerik kontrolüne bırak.
    if "." in ad and not ad.endswith(".dxf"):
        raise DxfAnalizHatasi(
            "Yalnızca **.dxf** uzantılı dosyalar desteklenir. Lütfen bir DXF dosyası yükleyin."
        )


def compute_dxf_metrics(
    uploaded_bytes: bytes,
    katman_secimi: str,
) -> tuple:
    """DXF'i okuyup önizleme figürü + toplam duvar uzunluğunu hesaplar.

    Yalnızca hesaplama yapar: kredi düşmez ve UI çizmez. Böylece çağıran taraf
    başarı/eşleşme durumuna göre kredi düşme kararını verebilir.

    Dönüş: ``(fig, total_length, hedef_katman, layer_hints)``.
    Hata durumunda ``DxfAnalizHatasi`` fırlatır.
    """
    for _name in ("ezdxf", "ezdxf.xref", "ezdxf.options"):
        logging.getLogger(_name).setLevel(logging.ERROR)
    with tempfile.NamedTemporaryFile(delete=False, suffix=".dxf") as tmp:
        tmp.write(uploaded_bytes)
        tmp_path = tmp.name
    try:
        plt.close("all")
        try:
            doc = ezdxf.readfile(tmp_path)
        except ezdxf.DXFStructureError as e:
            raise DxfAnalizHatasi(
                "DXF dosyası okunamadı; dosya bozuk ya da geçerli bir DXF değil. "
                "Dosyayı CAD programınızdan yeniden **DXF** olarak kaydedip tekrar deneyin."
            ) from e
        except (IOError, OSError) as e:
            raise DxfAnalizHatasi(
                "DXF dosyası açılamadı. Dosyanın zarar görmediğinden emin olup tekrar deneyin."
            ) from e
        msp = doc.modelspace()
        hedef_katman = (katman_secimi.strip().upper() or "DUVAR")
        fig, _ax, total_length, layer_hints = dxf_figure_from_modelspace(msp, hedef_katman)
        return fig, total_length, hedef_katman, layer_hints
    finally:
        if os.path.isfile(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


# --- VERİTABANI VE OTURUM ---
try:
    _sb_url = str(st.secrets["supabase"]["url"]).strip()
    _sb_key = str(st.secrets["supabase"]["key"]).strip()
except Exception:
    st.error("Veritabanı anahtarları eksik! Lütfen secrets.toml dosyasını kontrol edin.")
    st.stop()


@st.cache_resource
def _supabase_client():
    """Tek httpx oturumu; macOS LibreSSL / proxy kaynaklı TLS EOF hatalarını azaltır."""
    http = httpx.Client(
        http2=False,
        trust_env=False,
        timeout=httpx.Timeout(120.0, connect=60.0),
    )
    return create_client(
        _sb_url,
        _sb_key,
        options=SyncClientOptions(
            storage=SyncMemoryStorage(),
            httpx_client=http,
        ),
    )


try:
    supabase = _supabase_client()
except Exception as e:
    st.error(
        "Supabase istemcisi oluşturulamadı. Ağ, güvenlik duvarı veya SSL ortamını kontrol edin.\n\n"
        f"Ayrıntı: {e!s}"
    )
    st.stop()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_email" not in st.session_state:
    st.session_state.user_email = ""
if "dxf_hedef_katman" not in st.session_state:
    st.session_state.dxf_hedef_katman = "DUVAR"
if "dxf_last_metrics" not in st.session_state:
    st.session_state.dxf_last_metrics = None

inject_global_styles()


def get_user_data(email):
    email = email.lower().strip()
    local_users = st.session_state.setdefault("_local_users", {})
    try:
        response = supabase.table("users").select("*").eq("email", email).execute()
        if len(response.data) == 0:
            new_user = {"email": email, "credits": 0}
            supabase.table("users").insert(new_user).execute()
            return new_user
        return response.data[0]
    except Exception:
        # Supabase bağlantısı yoksa girişi bloklamamak için oturum içi yerel kullanıcıya düş.
        if not st.session_state.get("_db_fallback_notice_shown", False):
            st.warning(
                "Veritabanına bağlanılamadığı için geçici yerel modda çalışılıyor. "
                "Bu modda kredi bilgileri yalnızca bu oturumda saklanır."
            )
            st.session_state["_db_fallback_notice_shown"] = True
        if email not in local_users:
            local_users[email] = {"email": email, "credits": 1}
        return local_users[email]


def _invalidate_sidebar_user_cache() -> None:
    st.session_state.pop("_sidebar_user_info", None)
    st.session_state.pop("_sidebar_user_info_for_email", None)


def get_sidebar_user_info(email: str) -> dict:
    """Kenar çubuğu için kullanıcı satırı; her rerun'da Supabase çağırmaz (DXF yüklemesi sonrası yanıt için)."""
    em = email.lower().strip()
    if (
        st.session_state.get("_sidebar_user_info_for_email") == em
        and "_sidebar_user_info" in st.session_state
    ):
        return st.session_state["_sidebar_user_info"]
    data = get_user_data(em)
    st.session_state["_sidebar_user_info_for_email"] = em
    st.session_state["_sidebar_user_info"] = data
    return data


def _is_ios_client() -> bool:
    """iOS mağaza kabuğu: Capacitor `ios.appendUserAgent` ile işaretlenir (iPad masaüstü Safari UA'sında bile güvenilir)."""
    ua = ""
    try:
        headers = getattr(st.context, "headers", None)
        if headers:
            ua = str(headers.get("user-agent", "")).lower()
    except Exception:
        ua = ""
    if "metrajpronative/ios" in ua:
        return True
    return any(token in ua for token in ("iphone", "ipad", "ipod"))


def use_credit(email):
    user = get_user_data(email)
    if user["credits"] > 0:
        new_credits = user["credits"] - 1
        try:
            supabase.table("users").update({"credits": new_credits}).eq("email", email).execute()
        except Exception:
            email_l = email.lower().strip()
            local_users = st.session_state.setdefault("_local_users", {})
            local_users[email_l] = {"email": email_l, "credits": new_credits}
        _invalidate_sidebar_user_cache()
        return True
    return False


IOS_APP_MODE = _is_ios_client()


def _footer_link_attrs() -> str:
    """iOS mağaza WebView: target=_blank dış tarayıcıyı tetikleyebilir; aynı WebView'da kalsın."""
    return 'rel="noopener noreferrer"' if IOS_APP_MODE else 'target="_blank" rel="noopener noreferrer"'


def show_login_footer():
    st.markdown('<div class="footer-fixed-section">', unsafe_allow_html=True)
    col_leg1, col_leg2, col_leg3 = st.columns(3)
    with col_leg1:
        with st.expander("Gizlilik ve KVKK"):
            st.write("E-posta adresiniz sadece sisteme giriş ve bilet tanımlama amacıyla saklanır.")
    with col_leg2:
        with st.expander("Satış Sözleşmesi"):
            st.write("Satın alınan analiz hakları dijital içerik kapsamındadır ve anında tanımlanır.")
    with col_leg3:
        with st.expander("İade Politikası"):
            st.write("Dijital hizmetler (analiz hakları) Mesafeli Satış Sözleşmesi gereği iade kapsamı dışındadır.")
    st.markdown(
        f'<div class="copyright-text">© 2026 <a href="https://filemimarlik.com" {_footer_link_attrs()}>Fi-le Mimarlık & Yazılım</a>. Tüm hakları saklıdır.</div></div>',
        unsafe_allow_html=True,
    )


if not st.session_state.logged_in:
    st.markdown(
        '<div class="login-shell"><h1 class="centered-title" id="mimari-metraj-analizi">🏗️ İnşaat Metraj Analizi</h1></div>',
        unsafe_allow_html=True,
    )
    _, login_col, _ = st.columns([1, 6, 1])
    with login_col:
        email_input = st.text_input(
            "E-posta",
            placeholder="ornek@mail.com",
            label_visibility="collapsed",
        )

        if st.button("Giriş Yap", width="stretch"):
            if "@" in email_input and "." in email_input:
                user = get_user_data(email_input)
                st.session_state.user_email = user["email"]
                st.session_state.logged_in = True
                _invalidate_sidebar_user_cache()
                st.rerun()
            else:
                st.error("Lütfen geçerli bir e-posta adresi girin.")

        st.caption(
            "**Önemli:** Girdiğiniz e-posta adresi, hesabınızı tanımlamak amacıyla veri tabanında (Supabase) saklanır. "
            "Analiz hakları yalnızca bu e-postaya tanımlanır. Kredilerinizin doğru hesabınıza "
            "atanması için lütfen her zaman aynı e-posta adresiyle giriş yapın."
        )
        if IOS_APP_MODE:
            st.info(
                "**iOS uygulaması:** Arayüz sunucudan yüklenir; stabil **Wi‑Fi veya hücresel veri** gerekir. "
                "Beyaz ekranda kalırsanız uygulamayı kapatıp yeniden açın veya birkaç saniye bekleyin."
            )

    show_login_footer()
    st.stop()

user_info = get_sidebar_user_info(st.session_state.user_email)
bilet_sayisi = user_info["credits"]
has_credits = IOS_APP_MODE or (bilet_sayisi > 0)
_kullanici_goster = html.escape(st.session_state.user_email.strip())
_kredi_goster = html.escape(str(bilet_sayisi))

kat_yuksekligi = 2.85
birim = "cm"
uploaded = None

with st.sidebar:
    st.markdown(
        f"""
        <div class="user-info-card">
            <div class="user-name">Kullanıcı: {_kullanici_goster}</div>
            <div class="user-credits">Mevcut kredi: {_kredi_goster}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    with st.expander("📋 Proje / İhale Bilgileri"):
        st.text_input("Proje Adı", key="proje_adi", placeholder="Örn: Konut İnşaatı")
        st.text_input("İdare", key="idare_adi", placeholder="Örn: … Belediyesi")
        if "kesif_tarihi" not in st.session_state:
            st.session_state.kesif_tarihi = date.today().isoformat()
        st.text_input("Keşif Tarihi", key="kesif_tarihi")
        st.caption(f"Birim fiyat dönemi: **{BAYINDIRLIK_FIYAT_KAYNAGI}**")

    with st.expander("⚙️ Keşif Parametreleri"):
        st.number_input(
            "İç yüzey katsayısı (sıva/boya)",
            key="kesif_ic_yuzey_katsayi",
            value=2.0,
            min_value=1.0,
            step=0.5,
            help="Duvar alanı × katsayı = iç yüzey metrajı (iki yüz için 2).",
        )
        st.number_input(
            "Dış cephe oranı (mantolama/dış boya)",
            key="kesif_dis_cephe_oran",
            value=0.5,
            min_value=0.0,
            max_value=1.0,
            step=0.05,
            help="Toplam duvar alanının dış cepheye düşen oranı.",
        )

    if has_credits:
        # iOS / Safari dosya seçicide .dxf bazen gri kalıyor; bu yüzden tür filtresini kaldırıp
        # uzantı kontrolünü analiz butonunda yapıyoruz.
        uploaded = st.file_uploader("📁 DXF Dosyası Yükle")
        st.text_input(
            "Duvar Katmanı",
            key="dxf_hedef_katman",
            help="Metrajda sayılacak duvar çizgilerinin katman adı (boş veya eşleşmezse DUVAR kullanılır).",
        )
        kat_yuksekligi = st.number_input(
            "Kat Yüksekliği (m)",
            value=2.85,
            step=0.01,
        )
        birim = st.selectbox(
            "Çizim Birimi",
            ["cm", "mm", "m"],
            index=0,
            key="dxf_sidebar_cizim_birimi",
        )
    else:
        st.error("Analiz hakkınız kalmadı.")
        st.info("Bu sürümde uygulama içi harici ödeme bağlantısı bulunmuyor.")

    if IOS_APP_MODE:
        st.caption("iOS sürümünde uygulama içi harici ödeme bağlantısı kapalıdır.")

    with st.expander("Hesap İşlemleri"):
        delete_confirm = st.checkbox("Hesabımı ve kredi bilgilerimi kalıcı olarak sil")
        if st.button("Hesabımı Sil", width="stretch", type="secondary", disabled=not delete_confirm):
            try:
                supabase.table("users").delete().eq("email", st.session_state.user_email).execute()
                st.session_state.setdefault("_local_users", {}).pop(
                    st.session_state.user_email.lower().strip(), None
                )
                st.session_state.logged_in = False
                st.session_state.user_email = ""
                _invalidate_sidebar_user_cache()
                _clear_dxf_outcome()
                st.success("Hesabınız silindi.")
                st.rerun()
            except Exception as e:
                st.session_state.setdefault("_local_users", {}).pop(
                    st.session_state.user_email.lower().strip(), None
                )
                st.session_state.logged_in = False
                st.session_state.user_email = ""
                _invalidate_sidebar_user_cache()
                _clear_dxf_outcome()
                st.warning(
                    "Veritabanına erişilemediği için yerel oturum hesabı silindi. "
                    f"Ayrıntı: {e!s}"
                )
                st.rerun()

    if st.button("Güvenli Çıkış", width="stretch"):
        st.session_state.logged_in = False
        st.session_state.user_email = ""
        _invalidate_sidebar_user_cache()
        _clear_dxf_outcome()
        st.rerun()

st.title("İnşaat Metraj Analiz Paneli")

# Üst sekmeler: DUVAR (DXF), ardından üç YAPI sekmesi (İnşaat / Mekanik / Elektrik).
with st.container(key="metraj_root_tabs"):
    tab_dxf, tab_yaklasik, tab_yapi_mekanik, tab_yapi_elektrik = st.tabs(
        ["DUVAR", "YAKLAŞIK MALİYET", "YAPI İŞLERİ MEKANİK", "YAPI İŞLERİ ELEKTRİK"]
    )
    with tab_dxf:
        katman_secimi = str(st.session_state.get("dxf_hedef_katman", "DUVAR")).strip()

        if uploaded and st.button("📥 Analizi Başlat (1 Bilet)", type="primary"):
            fig = None
            try:
                dogrula_yuklenen_dosya(getattr(uploaded, "name", ""), uploaded.getvalue())
                with st.spinner("DXF işleniyor; büyük dosyalarda birkaç dakika sürebilir…"):
                    fig, total_length, hedef_katman, layer_hints = compute_dxf_metrics(
                        uploaded.getvalue(),
                        katman_secimi,
                    )
            except DxfAnalizHatasi as e:
                # Bilinen/anlaşılır hata: kredi düşme.
                _set_dxf_outcome({"kind": "error", "message": str(e)})
            except Exception as e:  # noqa: BLE001 - beklenmeyen hata; kredi düşme.
                logging.exception("DXF analizinde beklenmeyen hata")
                _set_dxf_outcome(
                    {"kind": "error", "message": f"DXF işlenirken beklenmeyen bir hata oluştu: {e}"}
                )
            else:
                ortak = {
                    "fig": fig,
                    "total_length": total_length,
                    "birim": birim,
                    "kat": kat_yuksekligi,
                    "hedef": hedef_katman,
                    "layer_hints": layer_hints,
                }
                if total_length <= 0.0:
                    # Eşleşen geometri yok: ücretsiz önizleme göster, kredi düşme.
                    _set_dxf_outcome({"kind": "nomatch", **ortak})
                elif IOS_APP_MODE or use_credit(st.session_state.user_email):
                    _set_dxf_outcome({"kind": "ok", **ortak})
                    _invalidate_sidebar_user_cache()
                else:
                    if fig is not None:
                        plt.close(fig)
                    _set_dxf_outcome({"kind": "error", "message": "Yetersiz analiz hakkı!"})
            # Kredi düşümü sonrası kenar çubuğu bakiyesini anında yansıtmak için yeniden çalıştır;
            # sonuç oturumda saklandığından ekranda kalır.
            st.rerun()

        has_outcome = isinstance(st.session_state.get("dxf_outcome"), dict)
        if not uploaded and not has_outcome:
            st.info(
                f"Hoş geldiniz **{st.session_state.user_email}**. Analiz için kenar çubuğundan DXF yükleyin. "
                "Dosya yüklendikten sonra analizi başlatabilirsiniz."
            )
        render_dxf_outcome()

    with tab_yaklasik:
        render_yaklasik_maliyet_paneli()

    with tab_yapi_mekanik:
        st.info("YAPI İŞLERİ MEKANİK — Bu bölüm yakında eklenecek.")

    with tab_yapi_elektrik:
        st.info("YAPI İŞLERİ ELEKTRİK — Bu bölüm yakında eklenecek.")

st.markdown(
    f"""
    <hr class="page-footer-hr" />
    <div class="page-footer-note">© 2026 <a href="https://filemimarlik.com" {_footer_link_attrs()}>Fi-le Mimarlık & Yazılım</a>.</div>
    """,
    unsafe_allow_html=True,
)
