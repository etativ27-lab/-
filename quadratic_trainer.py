import streamlit as st
import random

# Налаштування сторінки
st.set_page_config(page_title="Тренажер: Квадратні рівняння", page_icon="📐", layout="centered")

def format_equation(a, b, c):
    """Форматує рівняння у красивий LaTeX-вигляд."""
    part_a = f"{a}x^2" if abs(a) != 1 else ("-x^2" if a == -1 else "x^2")
    
    if b == 0:
        part_b = ""
    elif b == 1:
        part_b = " + x"
    elif b == -1:
        part_b = " - x"
    elif b > 0:
        part_b = f" + {b}x"
    else:
        part_b = f" - {abs(b)}x"

    if c == 0:
        part_c = ""
    elif c > 0:
        part_c = f" + {c}"
    else:
        part_c = f" - {abs(c)}"

    return f"{part_a}{part_b}{part_c} = 0"

def generate_new_equation(level=None):
    """Генерує нове рівняння відповідно до обраного рівня складності."""
    if level is None:
        level = st.session_state.get("difficulty", "Легкий (a = 1, цілі корені)")

    if level == "Легкий (a = 1, цілі корені)":
        a = 1
        if random.random() < 0.25:
            x1 = random.randint(-8, 8)
            roots = [x1]
            b = -2 * a * x1
            c = a * (x1 ** 2)
        else:
            x1 = random.randint(-8, 8)
            x2 = random.choice([i for i in range(-8, 9) if i != x1])
            roots = sorted([x1, x2])
            b = -a * (x1 + x2)
            c = a * x1 * x2

    elif level == "Середній (a ≠ 1, цілі корені)":
        a = random.choice([-4, -3, -2, 2, 3, 4])
        if random.random() < 0.25:
            x1 = random.randint(-6, 6)
            roots = [x1]
            b = -2 * a * x1
            c = a * (x1 ** 2)
        else:
            x1 = random.randint(-6, 6)
            x2 = random.choice([i for i in range(-6, 7) if i != x1])
            roots = sorted([x1, x2])
            b = -a * (x1 + x2)
            c = a * x1 * x2

    else:  # Складний (дробові корені або D < 0)
        case = random.random()
        if case < 0.3:
            # Випадок, коли дійсних коренів немає (D < 0)
            a = random.choice([-3, -2, -1, 1, 2, 3])
            b = random.randint(-6, 6)
            # Гарантуємо b^2 - 4ac < 0
            min_ac = (b ** 2) // 4 + 1
            c = random.randint(1, 8) if a > 0 else random.randint(-8, -1)
            while b ** 2 - 4 * a * c >= 0:
                c += 1 if a > 0 else -1
            roots = []
        else:
            # Випадок із десятковими дробовими коренями (кратними 0.5 або 0.25)
            a = random.choice([2, 4, -2, -4])
            num1 = random.randint(-9, 9)
            num2 = random.choice([i for i in range(-9, 10) if i != num1])
            x1 = num1 / abs(a)
            x2 = num2 / abs(a)
            roots = sorted([x1, x2])
            b = int(round(-a * (x1 + x2)))
            c = int(round(a * x1 * x2))

    D = b ** 2 - 4 * a * c

    st.session_state.eq = {"a": a, "b": b, "c": c, "D": D, "roots": roots}
    st.session_state.solved_current = False
    st.session_state.attempted_current = False
    
    # Очищаємо поля форми
    for key in ["in_a", "in_b", "in_c", "in_D", "in_x1", "in_x2"]:
        st.session_state[key] = ""
    st.session_state["no_roots"] = False

def on_difficulty_change():
    generate_new_equation(st.session_state.difficulty)

def reset_stats():
    st.session_state.score = 0
    st.session_state.first_try = 0
    st.session_state.total_solved = 0
    generate_new_equation()

# Ініціалізація змінних стану
if "score" not in st.session_state:
    st.session_state.score = 0
    st.session_state.first_try = 0
    st.session_state.total_solved = 0

if "eq" not in st.session_state:
    generate_new_equation()

# --- БІЧНА ПАНЕЛЬ (Налаштування та лічильник) ---
with st.sidebar:
    st.header("⚙️ Налаштування")
    st.selectbox(
        "Рівень складності:",
        [
            "Легкий (a = 1, цілі корені)",
            "Середній (a ≠ 1, цілі корені)",
            "Складний (дробові корені або D < 0)"
        ],
        key="difficulty",
        on_change=on_difficulty_change
    )
    
    st.divider()
    st.header("📊 Статистика учня")
    st.metric("Розв'язано рівнянь", st.session_state.total_solved)
    st.metric("З першої спроби", st.session_state.first_try)
    st.metric("Набрано балів", st.session_state.score)
    
    st.button("🗑️ Скинути статистику", on_click=reset_stats, use_container_width=True)

# --- ОСНОВНИЙ ІНТЕРФЕЙС ---
st.title("📐 Тренажер: Квадратні рівняння")
st.write("Визначте коефіцієнти, обчисліть дискримінант та знайдіть корені рівняння:")

eq_data = st.session_state.eq
st.latex(format_equation(eq_data["a"], eq_data["b"], eq_data["c"]))

with st.form("equation_form"):
    st.subheader("1. Коефіцієнти та дискримінант")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        in_a = st.text_input("Коефіцієнт a", key="in_a")
    with col2:
        in_b = st.text_input("Коефіцієнт b", key="in_b")
    with col3:
        in_c = st.text_input("Коефіцієнт c", key="in_c")
    with col4:
        in_D = st.text_input("Дискримінант D", key="in_D")

    st.subheader("2. Корені рівняння")
    no_roots = st.checkbox("Дійсних коренів немає (D < 0)", key="no_roots")
    
    col_x1, col_x2 = st.columns(2)
    with col_x1:
        in_x1 = st.text_input("Корінь x₁ (або єдиний x)", key="in_x1")
    with col_x2:
        in_x2 = st.text_input("Корінь x₂ (порожнє, якщо 1 корінь)", key="in_x2")

    submitted = st.form_submit_button("✅ Перевірити відповідь", type="primary", use_container_width=True)

if submitted:
    errors = []
    
    def parse_num(val):
        return float(val.strip().replace(",", "."))

    # Перевірка коефіцієнтів та дискримінанту
    checks = [("a", in_a), ("b", in_b), ("c", in_c), ("Дискримінант D", in_D)]
    for name, raw_val in checks:
        key_map = {"a": "a", "b": "b", "c": "c", "Дискримінант D": "D"}
        try:
            if abs(parse_num(raw_val) - eq_data[key_map[name]]) > 1e-5:
                errors.append(f"Неправильне значення для **{name}**")
        except ValueError:
            errors.append(f"Поле **{name}** заповнено некоректно або порожнє")

    # Перевірка коренів
    actual_roots = eq_data["roots"]
    if len(actual_roots) == 0:
        if not no_roots or in_x1.strip() != "" or in_x2.strip() != "":
            errors.append("Оскільки **D < 0**, позначте прапорець **«Дійсних коренів немає»** та залиште поля коренів порожніми.")
    else:
        if no_roots:
            errors.append("Це рівняння має дійсні корені (D ≥ 0), зніміть позначку «Дійсних коренів немає».")
        else:
            try:
                u_x1 = parse_num(in_x1)
                if len(actual_roots) == 1:
                    if abs(u_x1 - actual_roots[0]) > 1e-5 or in_x2.strip() != "":
                        errors.append("Помилка у коренях (рівняння має лише **один** корінь, поле x₂ має бути порожнім).")
                else:
                    u_x2 = parse_num(in_x2)
                    user_roots = sorted([u_x1, u_x2])
                    if abs(user_roots[0] - actual_roots[0]) > 1e-5 or abs(user_roots[1] - actual_roots[1]) > 1e-5:
                        errors.append("Неправильно знайдені корені **x₁** або **x₂**.")
            except ValueError:
                errors.append("Поля коренів заповнені некоректно або порожні.")

    # Нарахування балів та вивід результату
    if not errors:
        if not st.session_state.solved_current:
            # Бали залежно від складності
            diff = st.session_state.difficulty
            points = 1 if "Легкий" in diff else (2 if "Середній" in diff else 3)
            
            st.session_state.score += points
            st.session_state.total_solved += 1
            if not st.session_state.attempted_current:
                st.session_state.first_try += 1
            st.session_state.solved_current = True
            st.success(f"🎉 Чудово! Усе розв'язано абсолютно правильно! (+{points} бал.)")
        else:
            st.success("🎉 Це рівняння вже зараховано! Натисніть «Згенерувати нове рівняння».")
    else:
        st.session_state.attempted_current = True
        st.error("❌ Знайдено помилки:

" + "
".join(f"- {e}" for e in errors))

st.button("🔄 Згенерувати нове рівняння", on_click=generate_new_equation, use_container_width=True)
