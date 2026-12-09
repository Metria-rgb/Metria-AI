import streamlit as st
from pathlib import Path
from PIL import Image, ImageDraw

# ==========================================
# ФИРМЕННАЯ ИКОНКА METRIA.AI
# ==========================================

icon = Image.new("RGB", (128, 128), "#111315")
draw = ImageDraw.Draw(icon)

draw.rounded_rectangle(
    (2, 2, 125, 125),
    radius=25,
    fill="#111315",
    outline="#36393C",
    width=2
)

draw.polygon(
    [(22, 35), (64, 15), (106, 35), (64, 65)],
    fill="#694523"
)

draw.polygon(
    [
        (22, 94), (22, 35),
        (64, 65), (106, 35),
        (106, 94), (88, 94),
        (88, 69), (64, 87),
        (40, 69), (40, 94)
    ],
    fill="#F79432"
)

draw.line(
    [(22, 35), (64, 65), (106, 35)],
    fill="#FFB866",
    width=2
)

# ==========================================
# НАСТРОЙКИ САЙТА
# ==========================================

st.set_page_config(
    page_title="Metria.AI — Material Intelligence",
    page_icon=icon,
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# ДИЗАЙН INDUSTRIAL DARK
# ==========================================

st.markdown("""
<style>

.stApp {
    background: #111315;
}

[data-testid="stSidebar"] {
    background: #191C1F;
    border-right: 1px solid #36393C;
}

.block-container {
    max-width: 1400px;
    padding-top: 2rem;
}

.hero {
    background: linear-gradient(120deg, #24282C, #111315);
    border: 1px solid #414549;
    border-left: 4px solid #F79432;
    border-radius: 16px;
    padding: 35px;
    margin-bottom: 25px;
    animation: fadeIn 0.6s ease;
}

.hero h1 {
    font-size: 46px;
    margin: 10px 0;
}

.orange {
    color: #F79432;
}

.subtitle {
    color: #A7ABB0;
    font-size: 16px;
}

.brand {
    font-size: 32px;
    font-weight: 900;
    letter-spacing: 2px;
}

.stButton > button {
    width: 100%;
    min-height: 55px;
    background: #202326;
    border: 1px solid #36393C;
    border-radius: 10px;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    border-color: #F79432;
    color: #F79432;
    background: #2C2722;
    box-shadow: 0 0 15px rgba(247, 148, 50, 0.12);
}

.stButton > button[kind="primary"] {
    background: #35291E;
    border-color: #F79432;
    color: #F79432;
}

.footer {
    text-align: center;
    color: #777D83;
    font-size: 12px;
    padding: 25px;
    letter-spacing: 2px;
}

@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(8px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@media (max-width: 768px) {
    .hero {
        padding: 22px;
    }
    .hero h1 {
        font-size: 30px;
    }
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# РАЗДЕЛЫ САЙТА
# ==========================================

pages = {
    "home": "Главная",
    "selection": "Подбор материалов",
    "compare": "Сравнение материалов",
    "calculator": "Калькуляторы",
    "estimate": "Составление сметы",
    "library": "Библиотека материалов",
    "assistant": "ИИ-консультант",
    "history": "История"
}

icons = {
    "home": "◈",
    "selection": "🧱",
    "compare": "⚖️",
    "calculator": "📐",
    "estimate": "📋",
    "library": "📦",
    "assistant": "✦",
    "history": "📁"
}

# ==========================================
# НАВИГАЦИЯ
# ==========================================

if "page" not in st.session_state:
    st.session_state.page = "home"

requested_page = st.query_params.get("page")

if requested_page in pages:
    st.session_state.page = requested_page


def navigate(page):
    st.session_state.page = page
    st.query_params["page"] = page


# ==========================================
# БОКОВОЕ МЕНЮ
# ==========================================

with st.sidebar:

    st.image(icon, width=65)

    st.markdown("""
    <div class="brand">
        METRIA<span class="orange">.AI</span>
    </div>
    <div class="subtitle">
        MATERIAL INTELLIGENCE
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    st.caption("НАВИГАЦИЯ")

    for key, name in pages.items():

        st.button(
            f"{icons[key]}  {name}",
            key=f"nav_{key}",
            on_click=navigate,
            args=(key,),
            type="primary"
            if st.session_state.page == key
            else "secondary"
        )

    st.divider()

    st.caption("КОМАНДА")
    st.markdown("**ARCH X**")
    st.caption("АЖиОЗ 25-2")
    st.caption("METRIA.AI • 2026")


page = st.session_state.page

# ==========================================
# ГЛАВНАЯ СТРАНИЦА
# ==========================================

if page == "home":

    st.markdown("""
    <div class="hero">
        <div class="orange">
            ARCH X / INDUSTRIAL INTELLIGENCE
        </div>

        <h1>
            Строй разумно.<br>
            <span class="orange">
                Рассчитывай точно.
            </span>
        </h1>

        <div class="subtitle">
            Интеллектуальная платформа для подбора,
            сравнения и расчёта строительных материалов.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Интерактивный мегакомплекс

    st.subheader("METRIA INDUSTRIAL CAMPUS")

    st.caption(
        "Выберите объект для перехода в нужный раздел"
    )

    campus_file = Path(__file__).parent / "campus.html"

    if campus_file.exists():

        import streamlit.components.v1 as components

        components.html(
            campus_file.read_text(encoding="utf-8"),
            height=650,
            scrolling=False
        )

    else:

        st.info(
            "Интерактивный мегакомплекс "
            "готовится к подключению."
        )

    # Быстрый доступ

    st.subheader("Быстрый доступ")

    sections = [
        ("selection", "Подбор материалов"),
        ("compare", "Сравнение"),
        ("calculator", "Калькуляторы"),
        ("estimate", "Смета"),
        ("library", "Библиотека"),
        ("assistant", "ИИ-консультант")
    ]

    cols = st.columns(3)

    for index, (key, label) in enumerate(sections):

        with cols[index % 3]:

            st.button(
                f"{icons[key]} {label}",
                key=f"quick_{key}",
                on_click=navigate,
                args=(key,)
            )

# ==========================================
# ОСТАЛЬНЫЕ РАЗДЕЛЫ
# ==========================================

else:

    st.title(f"{icons[page]} {pages[page]}")

    st.info("Раздел находится в разработке.")

    st.button(
        "← Вернуться на главную",
        on_click=navigate,
        args=("home",)
    )

# ==========================================
# НИЖНЯЯ ЧАСТЬ САЙТА
# ==========================================

st.markdown("""
<div class="footer">
    METRIA.AI © 2026 • ARCH X • АЖиОЗ 25-2
</div>
""", unsafe_allow_html=True)
