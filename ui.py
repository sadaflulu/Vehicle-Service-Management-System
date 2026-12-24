"""Presentation only: theme CSS and small HTML blocks. No data or business logic."""
import html
import streamlit as st

CAR = ('<svg viewBox="0 0 240 90" width="100%" style="max-width:340px" aria-hidden="true">'
       '<path d="M10 62V50q2-9 20-12l30-5q22-23 52-23h30q28 2 45 24l32 7q12 4 12 15v6h-22'
       'a22 22 0 0 0-44 0H83a22 22 0 0 0-44 0z" fill="#fff"/>'
       '<path d="M75 33q18-16 37-16h8v17zm53-16h14q19 2 32 18l-46-1z" fill="#16294f"/>'
       '<g fill="#f2a900"><circle cx="61" cy="66" r="15"/><circle cx="187" cy="66" r="15"/></g></svg>')


def inject_css(dark):
    bg, card, text, line, side = (
        ("#111722", "#1b2332", "#eef2f8", "#33405a", "#0b111d") if dark
        else ("#f3f5f9", "#ffffff", "#172033", "#d8dee9", "#0f1f3d"))
    st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700&display=swap');
.stApp {{background:{bg}; color:{text};}}
.stApp, .stApp input, .stApp textarea, .stApp button {{font-family:'Barlow',sans-serif;}}
[data-testid="stHeader"] {{background:transparent;}}
.stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3 {{color:{text};}}
.block-container {{max-width:1200px; padding-top:3.5rem;}}
[data-testid="stSidebar"] {{background:{side};}}
[data-testid="stSidebar"] p, [data-testid="stSidebar"] label, [data-testid="stSidebar"] h3 {{color:#eef2f8;}}
[data-testid="stSidebar"] [role="radiogroup"] label {{width:100%; padding:.5rem .7rem; border-radius:8px;}}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {{background:#ffffff14;}}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{background:#ffffff1f; box-shadow:inset 4px 0 #f2a900;}}
.stButton button, .stFormSubmitButton button {{background:#1f4fb2; color:#fff; border:0; border-radius:8px;
  padding:.55rem 1.4rem; font-weight:600; transition:filter .15s;}}
.stButton button:hover, .stFormSubmitButton button:hover {{filter:brightness(1.18); color:#fff;}}
.stButton button:focus-visible, .stFormSubmitButton button:focus-visible {{outline:3px solid #f2a900;}}
.stApp button p {{color:inherit;}}
[data-testid="stSidebar"] .stButton button {{background:transparent; border:1px solid #ffffff55;}}
[data-testid="stForm"], [data-testid="stMetric"] {{background:{card}; border:1px solid {line};
  border-radius:12px; box-shadow:0 4px 14px #0f1f3d12;}}
[data-testid="stForm"] {{padding:1.4rem;}}
[data-testid="stMetric"] {{padding:1rem 1.2rem; border-top:4px solid #f2a900;}}
[data-testid="stMetric"] * {{color:{text};}}
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div {{background:{card}; border-color:{line}; border-radius:8px;}}
[data-baseweb="base-input"], .stApp input, .stApp textarea {{background:transparent; color:{text};}}
[data-testid="stNumberInput"] button {{background:{card}; color:{text};}}
[data-baseweb="popover"] ul, [data-baseweb="popover"] li {{background:{card}; color:{text};}}
[data-testid="stDataFrame"] {{border:1px solid {line}; border-radius:10px; overflow:hidden;}}
[data-testid="stAlert"] {{border-radius:10px;}}
.stApp h3 {{font-weight:600;}}
.banner, .hero {{background:linear-gradient(135deg,#0f1f3d,#1d3766); border-radius:14px;}}
.banner {{padding:1.2rem 1.6rem 0; margin-bottom:1rem;}}
.hero {{padding:2.4rem 2rem 0; min-height:460px; display:flex; flex-direction:column; justify-content:space-between;}}
.stApp .banner h1, .stApp .hero h1 {{color:#fff; padding:0; margin:0; font-weight:700;}}
.stApp .banner h1 {{font-size:1.9rem;}} .stApp .hero h1 {{font-size:2.5rem; line-height:1.1;}}
.stApp .banner p, .stApp .hero p {{color:#c9d5ea; margin:.4rem 0 1rem;}}
.road {{height:4px; margin:0 -1px; background:repeating-linear-gradient(90deg,#f2a900 0 28px,transparent 28px 46px);}}
.hero .road {{margin-bottom:1.6rem;}}
.who {{background:#ffffff12; border-radius:10px; padding:.8rem 1rem; color:#eef2f8; overflow-wrap:anywhere;}}
.who small {{display:block; color:#f2a900;}}
@media (max-width:640px) {{.hero {{min-height:0;}}}}
</style>""", unsafe_allow_html=True)


def action_style(choice):
    """Colour the page's action buttons by what they do."""
    for word, colour in (("Add", "#147a55"), ("Delete", "#c0362c")):
        if choice.startswith(word):
            st.markdown(
                f"<style>[data-testid='stMain'] .stButton button, [data-testid='stMain'] "
                f".stFormSubmitButton button {{background:{colour};}}</style>",
                unsafe_allow_html=True)


def banner(title):
    st.markdown(f'<div class="banner"><h1>{html.escape(title)}</h1>'
                '<p>Vehicle Service Management System</p><div class="road"></div></div>',
                unsafe_allow_html=True)


def hero():
    st.markdown('<div class="hero"><div><h1>Vehicle Service Management System</h1>'
                '<p>Customers, vehicles, services and payments in one place.</p></div>'
                f'<div style="text-align:center">{CAR}<div class="road"></div></div></div>',
                unsafe_allow_html=True)


def user_card(username, role):
    st.sidebar.markdown(f'<div class="who"><b>{html.escape(str(username))}</b>'
                        f'<small>{html.escape(str(role))}</small></div>', unsafe_allow_html=True)