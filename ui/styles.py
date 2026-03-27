"""
AnalytIQ - Custom Streamlit Styles
Simple, elegant, minimalist dark theme (Zinc/Slate aesthetic).
"""


def inject_custom_css():
    """Return custom CSS for the Streamlit app."""
    return """
    <style>
    /* ---- Import Fonts ---- */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* ---- Global ---- */
    .stApp {
        background: #09090b;
        font-family: 'Inter', sans-serif;
    }

    /* ---- Sidebar ---- */
    section[data-testid="stSidebar"] {
        background: #09090b !important;
        border-right: 1px solid #27272a;
    }

    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: #fafafa !important;
    }

    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown li {
        color: #a1a1aa !important;
    }

    /* ---- Headers ---- */
    h1, h2, h3 {
        color: #fafafa !important;
        font-weight: 700 !important;
        letter-spacing: -0.025em;
    }

    h1 {
        background: linear-gradient(90deg, #fafafa, #a1a1aa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 2.2rem !important;
        margin-bottom: 0.5rem !important;
    }

    /* ---- Text ---- */
    p, li, span, label {
        color: #d4d4d8 !important;
    }

    /* ---- Glass Cards ---- */
    .glass-card {
        background: #18181b;
        border: 1px solid #27272a;
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 16px;
        transition: all 0.2s ease;
    }

    .glass-card:hover {
        background: #27272a;
        border-color: #3f3f46;
        transform: translateY(-2px);
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.5);
    }

    /* ---- Metric Cards ---- */
    .metric-card {
        background: #18181b;
        border: 1px solid #27272a;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        transition: all 0.2s ease;
    }

    .metric-card:hover {
        border-color: #6366f1;
    }

    .metric-value {
        font-size: 2rem;
        font-weight: 800;
        color: #fafafa !important;
        margin: 0;
        letter-spacing: -0.025em;
    }

    .metric-label {
        font-size: 0.85rem;
        color: #a1a1aa !important;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin: 0;
    }

    /* ---- Buttons ---- */
    .stButton > button {
        background: #18181b !important;
        color: #fafafa !important;
        border: 1px solid #3f3f46 !important;
        border-radius: 8px !important;
        padding: 10px 24px !important;
        font-weight: 500 !important;
        font-size: 0.95rem !important;
        transition: all 0.2s ease !important;
    }

    .stButton > button:hover {
        background: #27272a !important;
        border-color: #6366f1 !important;
        color: #fff !important;
    }

    /* ---- File Uploader ---- */
    .stFileUploader {
        border: 1px dashed #3f3f46 !important;
        border-radius: 12px !important;
        padding: 20px !important;
        background: #18181b !important;
        transition: border-color 0.2s;
    }
    .stFileUploader:hover {
        border-color: #6366f1 !important;
    }

    /* ---- DataFrames ---- */
    .stDataFrame {
        border: 1px solid #27272a;
        border-radius: 8px;
        overflow: hidden;
    }

    /* ---- Tabs ---- */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: #09090b;
        border-bottom: 1px solid #27272a;
        padding: 0;
    }

    .stTabs [data-baseweb="tab"] {
        color: #a1a1aa !important;
        font-weight: 500;
        padding-bottom: 12px;
    }

    .stTabs [aria-selected="true"] {
        background: transparent !important;
        color: #fafafa !important;
        border-bottom: 2px solid #6366f1 !important;
    }

    /* ---- Chat Messages ---- */
    .stChatMessage {
        background: #18181b !important;
        border: 1px solid #27272a !important;
        border-radius: 12px !important;
    }

    /* ---- Spinner ---- */
    .stSpinner > div {
        border-color: #6366f1 !important;
    }

    /* ---- Expander ---- */
    .streamlit-expanderHeader {
        background: #18181b !important;
        border: 1px solid #27272a !important;
        border-radius: 8px !important;
        color: #fafafa !important;
    }

    /* ---- Status Badge ---- */
    .status-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.5px;
        text-transform: uppercase;
    }

    .status-running {
        background: rgba(234, 179, 8, 0.1);
        color: #eab308;
        border: 1px solid rgba(234, 179, 8, 0.2);
    }

    .status-done {
        background: rgba(34, 197, 94, 0.1);
        color: #22c55e;
        border: 1px solid rgba(34, 197, 94, 0.2);
    }

    .status-error {
        background: rgba(239, 68, 68, 0.1);
        color: #ef4444;
        border: 1px solid rgba(239, 68, 68, 0.2);
    }

    /* ---- Gradient Divider ---- */
    .gradient-divider {
        height: 1px;
        background: #27272a;
        border: none;
        margin: 24px 0;
    }

    /* ---- Agent Progress ---- */
    .agent-step {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 12px 16px;
        background: #18181b;
        border: 1px solid #27272a;
        border-radius: 8px;
        margin-bottom: 8px;
        border-left: 3px solid #3f3f46;
    }

    .agent-step.active {
        background: #18181b;
        border-left-color: #6366f1;
        animation: pulseBorder 2s infinite;
    }

    .agent-step.completed {
        border-left-color: #22c55e;
    }

    .agent-step.error-step {
        border-left-color: #ef4444;
    }

    @keyframes pulseBorder {
        0%, 100% { border-left-color: #6366f1; }
        50% { border-left-color: #a1a1aa; }
    }

    /* ---- Download Button ---- */
    .stDownloadButton > button {
        background: #fafafa !important;
        color: #09090b !important;
        border: none !important;
        font-weight: 600 !important;
    }

    .stDownloadButton > button:hover {
        background: #e4e4e7 !important;
        transform: translateY(-1px) !important;
    }

    /* ---- Scrollbar ---- */
    ::-webkit-scrollbar {
        width: 6px;
    }

    ::-webkit-scrollbar-track {
        background: transparent;
    }

    ::-webkit-scrollbar-thumb {
        background: #3f3f46;
        border-radius: 3px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: #52525b;
    }

    /* ---- Animations ---- */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(4px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .fade-in {
        animation: fadeIn 0.3s ease-out;
    }
    </style>
    """


def metric_card(label: str, value: str) -> str:
    """Generate HTML for a metric card."""
    return f"""
    <div class="metric-card">
        <p class="metric-value">{value}</p>
        <p class="metric-label">{label}</p>
    </div>
    """


def glass_card(content: str) -> str:
    """Wrap content in a glass card."""
    return f'<div class="glass-card fade-in">{content}</div>'


def gradient_divider() -> str:
    """Return a gradient divider HTML."""
    return '<div class="gradient-divider"></div>'


def status_badge(text: str, status: str = "running") -> str:
    """Generate a status badge. Status: 'running', 'done', 'error'."""
    return f'<span class="status-badge status-{status}">{text}</span>'
