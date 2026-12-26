"""Design tokens, Lucide SVG icons, category metadata, and CSS theme injection."""

from __future__ import annotations

import streamlit as st

THEMES = {
    "light": {
        "name": "light",
        "bg": "#F7F8FC",
        "surface": "#FFFFFF",
        "surface_subtle": "#F2F4F8",
        "surface_hover": "#F8F9FC",
        "sidebar_bg": "#FFFFFF",
        "primary": "#635BFF",
        "primary_hover": "#5249F5",
        "primary_soft": "rgba(99, 91, 255, 0.09)",
        "primary_border": "rgba(99, 91, 255, 0.22)",
        "secondary": "#8B5CF6",
        "secondary_soft": "rgba(139, 92, 246, 0.10)",
        "success": "#16A34A",
        "success_soft": "rgba(22, 163, 74, 0.10)",
        "danger": "#EF4444",
        "danger_soft": "rgba(239, 68, 68, 0.10)",
        "warning": "#D97706",
        "warning_soft": "rgba(217, 119, 6, 0.10)",
        "text": "#171923",
        "text_secondary": "#717784",
        "text_muted": "#98A1B2",
        "border": "#EAECF0",
        "border_strong": "#D8DCE5",
        "shadow_sm": "0 1px 2px rgba(16, 24, 40, 0.04)",
        "shadow_md": "0 4px 14px rgba(16, 24, 40, 0.06)",
        "shadow_lg": "0 12px 32px rgba(16, 24, 40, 0.08)",
        "grid_color": "#EAECF0",
    },
    "dark": {
        "name": "dark",
        "bg": "#0B0D13",
        "surface": "#131620",
        "surface_subtle": "#1A1E2B",
        "surface_hover": "#1D2231",
        "sidebar_bg": "#0F121B",
        "primary": "#7C74FF",
        "primary_hover": "#8E87FF",
        "primary_soft": "rgba(124, 116, 255, 0.16)",
        "primary_border": "rgba(124, 116, 255, 0.34)",
        "secondary": "#A78BFA",
        "secondary_soft": "rgba(167, 139, 250, 0.15)",
        "success": "#22C55E",
        "success_soft": "rgba(34, 197, 94, 0.14)",
        "danger": "#F87171",
        "danger_soft": "rgba(248, 113, 113, 0.14)",
        "warning": "#FBBF24",
        "warning_soft": "rgba(251, 191, 36, 0.14)",
        "text": "#F1F5F9",
        "text_secondary": "#94A3B8",
        "text_muted": "#64748B",
        "border": "#232838",
        "border_strong": "#32394E",
        "shadow_sm": "0 1px 2px rgba(0, 0, 0, 0.28)",
        "shadow_md": "0 6px 20px rgba(0, 0, 0, 0.34)",
        "shadow_lg": "0 16px 40px rgba(0, 0, 0, 0.45)",
        "grid_color": "#232838",
    },
}

# Crisp Lucide SVG icon paths (24x24 viewBox, stroke-based)
LUCIDE_PATHS: dict[str, str] = {
    "wallet": '<path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/>',
    "trending-up": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "trending-down": '<polyline points="22 17 13.5 8.5 8.5 13.5 2 7"/><polyline points="16 17 22 17 22 11"/>',
    "piggy-bank": '<path d="M19 5c-1.5 0-2.8 1.4-3 2-3.5-1.5-11-.3-11 5 0 1.8 0 3 2 4.5V20h4v-2h3v2h4v-4c1-.5 1.7-1 2-2h2v-4h-2c0-1-.5-1.5-1-2V5z"/><path d="M2 9v1c0 1.1.9 2 2 2h1"/><path d="M16 11h.01"/>',
    "utensils": '<path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2"/><path d="M7 2v20"/><path d="M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3Zm0 0v7"/>',
    "plane": '<path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>',
    "shopping-bag": '<path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4Z"/><path d="M3 6h18"/><path d="M16 10a4 4 0 0 1-8 0"/>',
    "receipt": '<path d="M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1Z"/><path d="M16 8h-6a2 2 0 1 0 0 4h4a2 2 0 1 1 0 4H8"/><path d="M12 17.5v-11"/>',
    "heart-pulse": '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/><path d="M3.22 12H9.5l.5-1 2 4.5 2-7 1.5 3.5h5.27"/>',
    "tag": '<path d="M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z"/><circle cx="7.5" cy="7.5" r=".5" fill="currentColor"/>',
    "briefcase": '<rect width="20" height="14" x="2" y="7" rx="2" ry="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>',
    "sparkles": '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>',
    "arrow-up-right": '<path d="M7 7h10v10"/><path d="M7 17 17 7"/>',
    "arrow-down-right": '<path d="m7 7 10 10"/><path d="M17 7v10H7"/>',
    "credit-card": '<rect width="20" height="14" x="2" y="5" rx="2"/><line x1="2" x2="22" y1="10" y2="10"/>',
    "calendar": '<path d="M8 2v4"/><path d="M16 2v4"/><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M3 10h18"/>',
    "inbox": '<polyline points="22 12 16 12 14 15 10 15 8 12 2 12"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
    "bell": '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>',
    "laptop": '<path d="M20 16V7a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v9m16 0H4m16 0 1.28 2.55a1 1 0 0 1-.9 1.45H3.62a1 1 0 0 1-.9-1.45L4 16"/>',
    "landmark": '<line x1="3" x2="21" y1="22" y2="22"/><line x1="6" x2="6" y1="18" y2="11"/><line x1="10" x2="10" y1="18" y2="11"/><line x1="14" x2="14" y1="18" y2="11"/><line x1="18" x2="18" y1="18" y2="11"/><polygon points="12 2 20 7 4 7"/>',
    "chart-pie": '<path d="M21 12c.552 0 1.005-.449.95-.998a10 10 0 0 0-8.953-8.951c-.55-.055-.998.398-.998.95v8a1 1 0 0 0 1 1z"/><path d="M21.21 15.89A10 10 0 1 1 8 2.83"/>',
}

# Restrained, harmonious fintech category colors + Lucide icon names
CATEGORY_META: dict[str, dict[str, str]] = {
    "Food": {"icon": "utensils", "color": "#F97316", "soft": "rgba(249, 115, 22, 0.11)"},
    "Travel": {"icon": "plane", "color": "#0EA5E9", "soft": "rgba(14, 165, 233, 0.11)"},
    "Shopping": {"icon": "shopping-bag", "color": "#8B5CF6", "soft": "rgba(139, 92, 246, 0.11)"},
    "Bills": {"icon": "receipt", "color": "#635BFF", "soft": "rgba(99, 91, 255, 0.11)"},
    "Health": {"icon": "heart-pulse", "color": "#EC4899", "soft": "rgba(236, 72, 153, 0.11)"},
    "Others": {"icon": "tag", "color": "#64748B", "soft": "rgba(100, 116, 139, 0.11)"},
    "Salary": {"icon": "briefcase", "color": "#16A34A", "soft": "rgba(22, 163, 74, 0.11)"},
    "Freelance": {"icon": "laptop", "color": "#10B981", "soft": "rgba(16, 185, 129, 0.11)"},
    "Investments": {"icon": "landmark", "color": "#14B8A6", "soft": "rgba(20, 184, 166, 0.11)"},
    "Other Income": {"icon": "sparkles", "color": "#22C55E", "soft": "rgba(34, 197, 94, 0.11)"},
}

FALLBACK_COLORS = [
    ("#635BFF", "rgba(99, 91, 255, 0.11)"),
    ("#0EA5E9", "rgba(14, 165, 233, 0.11)"),
    ("#10B981", "rgba(16, 185, 129, 0.11)"),
    ("#F59E0B", "rgba(245, 158, 11, 0.11)"),
    ("#8B5CF6", "rgba(139, 92, 246, 0.11)"),
    ("#64748B", "rgba(100, 116, 139, 0.11)"),
]


def get_theme(dark_mode: bool) -> dict[str, str]:
    """Return active color token dictionary."""
    return THEMES["dark"] if dark_mode else THEMES["light"]


def get_category_meta(category: str) -> dict[str, str]:
    """Return icon, primary color, and soft tint for a category."""
    if category in CATEGORY_META:
        return CATEGORY_META[category]
    idx = sum(ord(ch) for ch in str(category)) % len(FALLBACK_COLORS)
    color, soft = FALLBACK_COLORS[idx]
    return {"icon": "tag", "color": color, "soft": soft}


def icon_svg(name: str, size: int = 18, color: str = "currentColor", stroke_width: float = 1.9) -> str:
    """Render an inline Lucide SVG icon."""
    path = LUCIDE_PATHS.get(name, LUCIDE_PATHS["tag"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{stroke_width}" '
        f'stroke-linecap="round" stroke-linejoin="round" style="display:block;flex-shrink:0;">'
        f"{path}</svg>"
    )


def _vars_css(theme: dict[str, str]) -> str:
    """Build lightweight CSS variable overrides for the active theme."""
    t = theme
    return f"""
    <style>
    :root {{
        --bg: {t['bg']};
        --surface: {t['surface']};
        --surface-subtle: {t['surface_subtle']};
        --surface-hover: {t['surface_hover']};
        --sidebar-bg: {t['sidebar_bg']};
        --primary: {t['primary']};
        --primary-hover: {t['primary_hover']};
        --primary-soft: {t['primary_soft']};
        --primary-border: {t['primary_border']};
        --secondary: {t['secondary']};
        --secondary-soft: {t['secondary_soft']};
        --success: {t['success']};
        --success-soft: {t['success_soft']};
        --danger: {t['danger']};
        --danger-soft: {t['danger_soft']};
        --warning: {t['warning']};
        --warning-soft: {t['warning_soft']};
        --text: {t['text']};
        --text-secondary: {t['text_secondary']};
        --text-muted: {t['text_muted']};
        --border: {t['border']};
        --border-strong: {t['border_strong']};
        --shadow-sm: {t['shadow_sm']};
        --shadow-md: {t['shadow_md']};
        --shadow-lg: {t['shadow_lg']};
    }}
    </style>
    """


def inject_styles(theme: dict[str, str]) -> None:
    """Inject static design system CSS once and swap only theme tokens on toggle."""
    st.html(_STATIC_CSS)
    st.html(_vars_css(theme))


_STATIC_CSS = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    /* ===== Global Base ===== */
    html, body, [class*="css"], .stApp {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
        color: var(--text) !important;
        background-color: var(--bg) !important;
        -webkit-font-smoothing: antialiased;
        -moz-osx-font-smoothing: grayscale;
    }}

    .stApp {{
        background: var(--bg) !important;
        transition: background-color 0.2s ease, color 0.15s ease;
    }}

    /* Clean up default Streamlit chrome */
    #MainMenu, footer {{ visibility: hidden; height: 0; }}
    [data-testid="stDecoration"] {{ display: none !important; }}
    header[data-testid="stHeader"] {{
        background: transparent !important;
        height: 2.5rem !important;
    }}
    header[data-testid="stHeader"] button {{
        color: var(--text-secondary) !important;
    }}

    /* Main content container (no rerun replay animation to prevent flicker) */
    .main .block-container,
    [data-testid="stMainBlockContainer"] {{
        max-width: 1360px !important;
        padding: 1.5rem 2.25rem 3.5rem 2.25rem !important;
    }}

    /* Typography */
    h1, h2, h3, h4, h5, h6, p, label, span {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }}

    .tabular {{
        font-variant-numeric: tabular-nums;
        font-feature-settings: "tnum" 1, "cv02" 1, "cv03" 1;
    }}

    /* ===== Sidebar ===== */
    section[data-testid="stSidebar"] {{
        background: var(--sidebar-bg) !important;
        border-right: 1px solid var(--border) !important;
        width: 262px !important;
        min-width: 262px !important;
    }}
    section[data-testid="stSidebar"] > div {{
        background: var(--sidebar-bg) !important;
        padding: 1.15rem 0.9rem 1.25rem 0.9rem !important;
    }}
    section[data-testid="stSidebar"] hr {{
        border-color: var(--border) !important;
        margin: 0.9rem 0 !important;
    }}
    [data-testid="stSidebarCollapseButton"] button {{
        color: var(--text-secondary) !important;
    }}

    /* Brand header */
    .fx-brand {{
        display: flex;
        align-items: center;
        gap: 0.72rem;
        padding: 0.3rem 0.45rem 1.1rem 0.45rem;
    }}
    .fx-brand-mark {{
        width: 36px;
        height: 36px;
        border-radius: 10px;
        background: linear-gradient(135deg, #635BFF 0%, #8B5CF6 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 4px 12px rgba(99, 91, 255, 0.28);
        flex-shrink: 0;
    }}
    .fx-brand-text {{
        display: flex;
        flex-direction: column;
        line-height: 1.15;
    }}
    .fx-brand-name {{
        font-size: 0.95rem;
        font-weight: 700;
        color: var(--text);
        letter-spacing: -0.02em;
    }}
    .fx-brand-sub {{
        font-size: 0.68rem;
        font-weight: 600;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-top: 2px;
    }}

    .fx-nav-label {{
        font-size: 0.68rem;
        font-weight: 600;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.07em;
        padding: 0.4rem 0.65rem 0.45rem 0.65rem;
    }}

    /* Sidebar navigation buttons */
    section[data-testid="stSidebar"] .stButton > button {{
        width: 100% !important;
        justify-content: flex-start !important;
        text-align: left !important;
        border-radius: 10px !important;
        padding: 0.56rem 0.8rem !important;
        font-size: 0.88rem !important;
        font-weight: 500 !important;
        border: 1px solid transparent !important;
        transition: all 0.16s ease !important;
        box-shadow: none !important;
        min-height: 2.5rem !important;
        margin-bottom: 0.15rem !important;
    }}
    /* Inactive nav item (tertiary) */
    section[data-testid="stSidebar"] .stButton > button[kind="tertiary"] {{
        background: transparent !important;
        color: var(--text-secondary) !important;
    }}
    section[data-testid="stSidebar"] .stButton > button[kind="tertiary"]:hover {{
        background: var(--surface-subtle) !important;
        color: var(--text) !important;
        transform: translateX(2px);
    }}
    /* Active nav item (primary) */
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
        background: var(--primary-soft) !important;
        color: var(--primary) !important;
        border: 1px solid var(--primary-border) !important;
        font-weight: 600 !important;
        box-shadow: inset 3px 0 0 var(--primary) !important;
    }}
    section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {{
        background: var(--primary-soft) !important;
        color: var(--primary) !important;
    }}
    /* Sidebar secondary CTA */
    section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {{
        background: var(--surface-subtle) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
        justify-content: center !important;
        font-weight: 600 !important;
    }}
    section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {{
        border-color: var(--primary-border) !important;
        color: var(--primary) !important;
        background: var(--primary-soft) !important;
    }}

    /* Sidebar user profile card */
    .fx-profile-card {{
        display: flex;
        align-items: center;
        gap: 0.7rem;
        padding: 0.65rem 0.72rem;
        border-radius: 12px;
        background: var(--surface-subtle);
        border: 1px solid var(--border);
        margin-top: 0.65rem;
        transition: border-color 0.16s ease;
    }}
    .fx-profile-card:hover {{
        border-color: var(--border-strong);
    }}
    .fx-avatar {{
        width: 34px;
        height: 34px;
        border-radius: 50%;
        background: linear-gradient(135deg, #635BFF 0%, #8B5CF6 100%);
        color: #FFFFFF;
        font-size: 0.8rem;
        font-weight: 700;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        letter-spacing: 0.02em;
    }}
    .fx-profile-meta {{
        min-width: 0;
        display: flex;
        flex-direction: column;
        line-height: 1.25;
    }}
    .fx-profile-name {{
        font-size: 0.84rem;
        font-weight: 600;
        color: var(--text);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .fx-profile-role {{
        font-size: 0.72rem;
        color: var(--text-muted);
    }}

    /* ===== Buttons (Main Area) ===== */
    .stButton > button,
    .stDownloadButton > button {{
        border-radius: 10px !important;
        font-weight: 600 !important;
        font-size: 0.86rem !important;
        padding: 0.5rem 1rem !important;
        transition: all 0.16s ease !important;
        min-height: 2.5rem !important;
    }}
    .stButton > button[kind="primary"],
    .stDownloadButton > button[kind="primary"] {{
        background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        box-shadow: 0 2px 10px rgba(99, 91, 255, 0.24) !important;
    }}
    .stButton > button[kind="primary"]:hover,
    .stDownloadButton > button[kind="primary"]:hover {{
        transform: translateY(-1px);
        box-shadow: 0 6px 18px rgba(99, 91, 255, 0.34) !important;
        filter: brightness(1.03);
    }}
    .stButton > button[kind="secondary"],
    .stDownloadButton > button[kind="secondary"] {{
        background: var(--surface) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
        box-shadow: var(--shadow-sm) !important;
    }}
    .stButton > button[kind="secondary"]:hover,
    .stDownloadButton > button[kind="secondary"]:hover {{
        border-color: var(--border-strong) !important;
        background: var(--surface-hover) !important;
        transform: translateY(-1px);
    }}
    .stButton > button[kind="tertiary"] {{
        color: var(--primary) !important;
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        padding: 0.35rem 0.65rem !important;
    }}
    .stButton > button[kind="tertiary"]:hover {{
        background: var(--primary-soft) !important;
    }}

    /* Form inputs */
    div[data-baseweb="input"],
    div[data-baseweb="select"] > div,
    div[data-baseweb="textarea"] {{
        background-color: var(--surface) !important;
        border-color: var(--border) !important;
        border-radius: 10px !important;
        color: var(--text) !important;
        transition: border-color 0.15s ease, box-shadow 0.15s ease !important;
    }}
    div[data-baseweb="input"]:focus-within,
    div[data-baseweb="select"] > div:focus-within,
    div[data-baseweb="textarea"]:focus-within {{
        border-color: var(--primary) !important;
        box-shadow: 0 0 0 3px var(--primary-soft) !important;
    }}
    div[data-baseweb="input"] input,
    div[data-baseweb="textarea"] textarea,
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] input {{
        color: var(--text) !important;
    }}
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label {{
        font-size: 0.8rem !important;
        font-weight: 600 !important;
        color: var(--text-secondary) !important;
    }}
    /* Dropdown popovers */
    ul[data-baseweb="menu"],
    div[data-baseweb="popover"] > div {{
        background-color: var(--surface) !important;
        border-color: var(--border) !important;
        color: var(--text) !important;
        border-radius: 12px !important;
        box-shadow: var(--shadow-lg) !important;
    }}
    li[role="option"] {{
        color: var(--text) !important;
    }}
    li[role="option"]:hover,
    li[aria-selected="true"] {{
        background-color: var(--surface-subtle) !important;
    }}
    /* Popover trigger */
    [data-testid="stPopover"] > button {{
        border-radius: 10px !important;
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        color: var(--text) !important;
        box-shadow: var(--shadow-sm) !important;
        min-height: 2.5rem !important;
    }}
    [data-testid="stPopover"] > button:hover {{
        border-color: var(--border-strong) !important;
        background: var(--surface-hover) !important;
    }}
    /* Segmented control & pills */
    [data-testid="stButtonGroup"] button {{
        border-radius: 9px !important;
        border-color: var(--border) !important;
        font-weight: 600 !important;
        font-size: 0.82rem !important;
        color: var(--text-secondary) !important;
        background: var(--surface) !important;
    }}
    [data-testid="stButtonGroup"] button[aria-pressed="true"],
    [data-testid="stButtonGroup"] button[kind="segmented_controlActive"] {{
        background: var(--primary-soft) !important;
        color: var(--primary) !important;
        border-color: var(--primary-border) !important;
    }}
    /* Modals */
    div[data-testid="stDialog"] > div[role="dialog"] {{
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: 18px !important;
        box-shadow: var(--shadow-lg) !important;
        color: var(--text) !important;
    }}
    div[data-testid="stDialog"] h2 {{
        color: var(--text) !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em !important;
    }}
    /* Tabs */
    button[data-baseweb="tab"] {{
        color: var(--text-secondary) !important;
        font-weight: 600 !important;
        font-size: 0.86rem !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: var(--primary) !important;
    }}
    div[data-baseweb="tab-highlight"] {{
        background-color: var(--primary) !important;
    }}
    /* Bordered containers (surface cards) */
    [data-testid="stVerticalBlockBorderWrapper"] > div:has(> [data-testid="stVerticalBlock"]) {{
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: 16px !important;
        box-shadow: var(--shadow-sm) !important;
        padding: 1.25rem 1.35rem !important;
        transition: border-color 0.18s ease, box-shadow 0.18s ease !important;
    }}
    /* Toggle labels */
    [data-testid="stToggle"] label,
    [data-testid="stCheckbox"] label,
    [data-testid="stRadio"] label {{
        color: var(--text) !important;
    }}
    /* File uploader */
    [data-testid="stFileUploaderDropzone"] {{
        background: var(--surface-subtle) !important;
        border: 1.5px dashed var(--border-strong) !important;
        border-radius: 14px !important;
        color: var(--text) !important;
    }}
    [data-testid="stFileUploaderDropzone"] button {{
        background: var(--surface) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
    }}
    /* Divider */
    [data-testid="stDivider"] hr, hr {{
        border-color: var(--border) !important;
    }}
    /* Progress bar */
    [data-testid="stProgress"] > div > div > div {{
        background-color: var(--surface-subtle) !important;
        border-radius: 999px !important;
        height: 10px !important;
    }}
    [data-testid="stProgress"] > div > div > div > div {{
        background: linear-gradient(90deg, var(--primary) 0%, var(--secondary) 100%) !important;
        border-radius: 999px !important;
    }}
    [data-testid="stProgress"] p {{
        color: var(--text-secondary) !important;
        font-size: 0.8rem !important;
        font-weight: 500 !important;
    }}
    /* Captions & markdown text */
    [data-testid="stCaptionContainer"] p,
    .stCaption {{
        color: var(--text-secondary) !important;
    }}
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li {{
        color: var(--text) !important;
    }}
    /* Hide number input steppers subtly */
    button[data-testid="stNumberInputStepDown"],
    button[data-testid="stNumberInputStepUp"] {{
        background: transparent !important;
        color: var(--text-secondary) !important;
        border-color: var(--border) !important;
    }}

    /* ===== Top Header ===== */
    .fx-header-left {{
        display: flex;
        flex-direction: column;
        gap: 0.15rem;
    }}
    .fx-greeting {{
        font-size: 1.65rem;
        font-weight: 700;
        letter-spacing: -0.03em;
        color: var(--text);
        line-height: 1.2;
        margin: 0;
    }}
    .fx-subtitle {{
        font-size: 0.88rem;
        color: var(--text-secondary);
        font-weight: 400;
        margin: 0;
    }}
    .fx-page-title {{
        font-size: 1.6rem;
        font-weight: 700;
        letter-spacing: -0.03em;
        color: var(--text);
        line-height: 1.2;
        margin: 0;
    }}
    .fx-header-pill {{
        display: inline-flex;
        align-items: center;
        gap: 0.55rem;
        padding: 0.38rem 0.72rem 0.38rem 0.42rem;
        border-radius: 999px;
        background: var(--surface);
        border: 1px solid var(--border);
        box-shadow: var(--shadow-sm);
        font-size: 0.82rem;
        font-weight: 600;
        color: var(--text);
        white-space: nowrap;
        height: 40px;
    }}
    .fx-header-avatar {{
        width: 28px;
        height: 28px;
        border-radius: 50%;
        background: linear-gradient(135deg, #635BFF 0%, #8B5CF6 100%);
        color: #FFFFFF;
        font-size: 0.72rem;
        font-weight: 700;
        display: flex;
        align-items: center;
        justify-content: center;
    }}
    .fx-header-right {{
        display: flex;
        justify-content: flex-end;
        align-items: center;
        height: 40px;
    }}

    /* ===== KPI Summary Cards ===== */
    .fx-kpi-grid {{
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 1rem;
        margin: 1rem 0 1.35rem 0;
    }}
    .fx-kpi-card {{
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 1.2rem 1.25rem 1.15rem 1.25rem;
        box-shadow: var(--shadow-sm);
        position: relative;
        overflow: hidden;
        transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
    }}
    .fx-kpi-card::before {{
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 2.5px;
        background: var(--accent, var(--primary));
        opacity: 0.85;
    }}
    .fx-kpi-card:hover {{
        transform: translateY(-2px);
        box-shadow: var(--shadow-md);
        border-color: var(--border-strong);
    }}
    .fx-kpi-top {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 0.85rem;
    }}
    .fx-kpi-label {{
        font-size: 0.81rem;
        font-weight: 500;
        color: var(--text-secondary);
        letter-spacing: -0.005em;
    }}
    .fx-kpi-icon {{
        width: 34px;
        height: 34px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }}
    .fx-kpi-value {{
        font-size: 1.72rem;
        font-weight: 700;
        color: var(--text);
        letter-spacing: -0.03em;
        line-height: 1.15;
        font-variant-numeric: tabular-nums;
        margin-bottom: 0.65rem;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .fx-kpi-foot {{
        display: flex;
        align-items: center;
        gap: 0.45rem;
        flex-wrap: wrap;
        font-size: 0.76rem;
        color: var(--text-muted);
    }}
    .fx-delta {{
        display: inline-flex;
        align-items: center;
        gap: 2px;
        padding: 0.14rem 0.48rem;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 600;
        font-variant-numeric: tabular-nums;
    }}
    .fx-delta-pos {{
        background: var(--success-soft);
        color: var(--success);
    }}
    .fx-delta-neg {{
        background: var(--danger-soft);
        color: var(--danger);
    }}
    .fx-delta-neutral {{
        background: var(--surface-subtle);
        color: var(--text-secondary);
    }}

    /* ===== Section Headers ===== */
    .fx-section-head {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 0.65rem;
    }}
    .fx-section-title {{
        font-size: 0.98rem;
        font-weight: 650;
        color: var(--text);
        letter-spacing: -0.015em;
        margin: 0;
    }}
    .fx-section-sub {{
        font-size: 0.78rem;
        color: var(--text-secondary);
        margin: 0.12rem 0 0 0;
    }}

    /* ===== Transaction Ledger (Desktop Grid + Mobile Card) ===== */
    .fx-tx-wrap {{
        width: 100%;
        border: 1px solid var(--border);
        border-radius: 14px;
        overflow: hidden;
        background: var(--surface);
    }}
    .fx-tx-head,
    .fx-tx-row {{
        display: grid;
        grid-template-columns: minmax(180px, 2.2fr) minmax(110px, 1.1fr) minmax(95px, 0.95fr) minmax(110px, 1.05fr) minmax(115px, 1fr);
        align-items: center;
        gap: 0.75rem;
        padding: 0.78rem 1.15rem;
    }}
    .fx-tx-head {{
        background: var(--surface-subtle);
        border-bottom: 1px solid var(--border);
        font-size: 0.72rem;
        font-weight: 600;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }}
    .fx-tx-row {{
        border-bottom: 1px solid var(--border);
        transition: background-color 0.14s ease;
    }}
    .fx-tx-row:last-child {{
        border-bottom: none;
    }}
    .fx-tx-row:hover {{
        background: var(--surface-hover);
    }}
    .fx-tx-main {{
        display: flex;
        align-items: center;
        gap: 0.75rem;
        min-width: 0;
    }}
    .fx-tx-icon {{
        width: 36px;
        height: 36px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }}
    .fx-tx-title-wrap {{
        min-width: 0;
        display: flex;
        flex-direction: column;
    }}
    .fx-tx-title {{
        font-size: 0.87rem;
        font-weight: 600;
        color: var(--text);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .fx-tx-note {{
        font-size: 0.74rem;
        color: var(--text-muted);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .fx-cat-pill {{
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.22rem 0.62rem;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 600;
        width: fit-content;
        white-space: nowrap;
    }}
    .fx-cat-dot {{
        width: 6px;
        height: 6px;
        border-radius: 50%;
    }}
    .fx-tx-date,
    .fx-tx-method {{
        font-size: 0.82rem;
        color: var(--text-secondary);
        font-variant-numeric: tabular-nums;
    }}
    .fx-tx-amount-col {{
        text-align: right;
        display: flex;
        flex-direction: column;
        align-items: flex-end;
    }}
    .fx-tx-amount {{
        font-size: 0.9rem;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
        letter-spacing: -0.015em;
    }}
    .fx-tx-amt-exp {{ color: var(--text); }}
    .fx-tx-amt-inc {{ color: var(--success); }}
    .fx-tx-type {{
        font-size: 0.69rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }}
    .fx-tx-type-inc {{ color: var(--success); }}
    .fx-tx-type-exp {{ color: var(--text-muted); }}

    /* ===== Donut Legend ===== */
    .fx-legend {{
        display: flex;
        flex-direction: column;
        gap: 0.55rem;
        margin-top: 0.5rem;
    }}
    .fx-legend-row {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        font-size: 0.82rem;
        padding: 0.28rem 0.45rem;
        border-radius: 8px;
        transition: background 0.14s ease;
    }}
    .fx-legend-row:hover {{
        background: var(--surface-subtle);
    }}
    .fx-legend-left {{
        display: flex;
        align-items: center;
        gap: 0.52rem;
        color: var(--text);
        font-weight: 500;
    }}
    .fx-legend-dot {{
        width: 9px;
        height: 9px;
        border-radius: 3px;
        flex-shrink: 0;
    }}
    .fx-legend-right {{
        display: flex;
        align-items: center;
        gap: 0.65rem;
        font-variant-numeric: tabular-nums;
    }}
    .fx-legend-val {{
        font-weight: 600;
        color: var(--text);
    }}
    .fx-legend-pct {{
        font-size: 0.74rem;
        font-weight: 600;
        color: var(--text-secondary);
        min-width: 42px;
        text-align: right;
    }}

    /* ===== Category Cards Grid ===== */
    .fx-cat-grid {{
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 1rem;
        margin-top: 0.75rem;
    }}
    .fx-cat-card {{
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 1.15rem 1.2rem;
        box-shadow: var(--shadow-sm);
        transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
    }}
    .fx-cat-card:hover {{
        transform: translateY(-2px);
        box-shadow: var(--shadow-md);
        border-color: var(--border-strong);
    }}
    .fx-cat-card-top {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 0.85rem;
    }}
    .fx-cat-card-title {{
        display: flex;
        align-items: center;
        gap: 0.62rem;
        font-size: 0.92rem;
        font-weight: 650;
        color: var(--text);
    }}
    .fx-cat-card-val {{
        font-size: 1.35rem;
        font-weight: 700;
        color: var(--text);
        letter-spacing: -0.025em;
        font-variant-numeric: tabular-nums;
        margin-bottom: 0.55rem;
    }}
    .fx-mini-bar {{
        width: 100%;
        height: 6px;
        border-radius: 999px;
        background: var(--surface-subtle);
        overflow: hidden;
        margin-bottom: 0.45rem;
    }}
    .fx-mini-bar-fill {{
        height: 100%;
        border-radius: 999px;
        transition: width 0.35s ease;
    }}
    .fx-cat-card-meta {{
        display: flex;
        justify-content: space-between;
        font-size: 0.75rem;
        color: var(--text-secondary);
        font-variant-numeric: tabular-nums;
    }}

    /* ===== Budget Progress Card ===== */
    .fx-budget-card {{
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 1.1rem 1.25rem;
        box-shadow: var(--shadow-sm);
        margin-bottom: 0.75rem;
    }}
    .fx-budget-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.5rem;
    }}
    .fx-budget-name {{
        display: flex;
        align-items: center;
        gap: 0.55rem;
        font-size: 0.88rem;
        font-weight: 600;
        color: var(--text);
    }}
    .fx-budget-nums {{
        font-size: 0.82rem;
        color: var(--text-secondary);
        font-variant-numeric: tabular-nums;
    }}
    .fx-budget-nums strong {{
        color: var(--text);
    }}

    /* ===== Empty State ===== */
    .fx-empty {{
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 2.6rem 1.5rem;
        border: 1px dashed var(--border-strong);
        border-radius: 14px;
        background: var(--surface-subtle);
    }}
    .fx-empty-icon {{
        width: 48px;
        height: 48px;
        border-radius: 14px;
        background: var(--surface);
        border: 1px solid var(--border);
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 0.85rem;
        box-shadow: var(--shadow-sm);
    }}
    .fx-empty-title {{
        font-size: 0.94rem;
        font-weight: 650;
        color: var(--text);
        margin: 0 0 0.28rem 0;
    }}
    .fx-empty-sub {{
        font-size: 0.81rem;
        color: var(--text-secondary);
        max-width: 340px;
        margin: 0;
    }}

    /* ===== Notification Items ===== */
    .fx-alert-item {{
        display: flex;
        align-items: flex-start;
        gap: 0.65rem;
        padding: 0.65rem 0.72rem;
        border-radius: 10px;
        background: var(--surface-subtle);
        border: 1px solid var(--border);
        margin-bottom: 0.45rem;
        font-size: 0.81rem;
        color: var(--text);
    }}
    .fx-alert-dot {{
        width: 8px;
        height: 8px;
        border-radius: 50%;
        margin-top: 5px;
        flex-shrink: 0;
    }}

    /* ===== Metric Cards (Secondary) ===== */
    .fx-stat-strip {{
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 0.9rem;
        margin: 0.75rem 0 1.25rem 0;
    }}
    .fx-stat-box {{
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 0.95rem 1.1rem;
        box-shadow: var(--shadow-sm);
    }}
    .fx-stat-label {{
        font-size: 0.75rem;
        font-weight: 500;
        color: var(--text-secondary);
        margin-bottom: 0.35rem;
    }}
    .fx-stat-val {{
        font-size: 1.25rem;
        font-weight: 700;
        color: var(--text);
        letter-spacing: -0.025em;
        font-variant-numeric: tabular-nums;
    }}

    /* ===== Native Dataframes & Vega ===== */
    [data-testid='stDataFrame'],
    [data-testid='stDataEditor'] {{
        border: 1px solid var(--border);
        border-radius: 12px;
        overflow: hidden;
    }}

    /* ===== Responsive Design ===== */
    @media (max-width: 1100px) {{
        .fx-kpi-grid,
        .fx-stat-strip {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }}
        .fx-cat-grid {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }}
    }}

    @media (max-width: 768px) {{
        .main .block-container,
        [data-testid="stMainBlockContainer"] {{
            padding: 1rem 1rem 2.5rem 1rem !important;
        }}
        .fx-kpi-grid,
        .fx-stat-strip,
        .fx-cat-grid {{
            grid-template-columns: 1fr;
        }}
        .fx-greeting {{
            font-size: 1.35rem;
        }}
        /* Transform transaction table rows into mobile cards */
        .fx-tx-head {{
            display: none;
        }}
        .fx-tx-row {{
            grid-template-columns: 1fr auto;
            grid-template-areas:
                "main amount"
                "meta date";
            gap: 0.45rem 0.75rem;
            padding: 0.9rem 0.95rem;
        }}
        .fx-tx-main {{ grid-area: main; }}
        .fx-tx-amount-col {{ grid-area: amount; }}
        .fx-tx-cat-cell {{ grid-area: meta; }}
        .fx-tx-date {{ grid-area: date; text-align: right; font-size: 0.75rem; }}
        .fx-tx-method {{ display: none; }}
    }}
    </style>
""".replace("{{", "{").replace("}}", "}")
