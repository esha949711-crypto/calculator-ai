
import streamlit as st
import sympy as sp
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import math
import ast
import re
from datetime import datetime

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Calculator AI | Smart Math Studio",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# DESIGN SYSTEM
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

:root {
    --background: #0b1120;
    --surface: #141e32;
    --surface2: #1b2942;
    --border: #2b3c58;
    --primary: #8294ff;
    --cyan: #43d9d0;
    --text: #f4f7ff;
    --muted: #a4b2ca;
}

.stApp {
    background: radial-gradient(ellipse at 15% 0%, #1a2b4b 0%, #0b1120 50%);
    color: var(--text);
    font-family: 'Inter', sans-serif;
}

[data-testid="stSidebar"] {
    background: #101a2d;
    border-right: 1px solid var(--border);
}

[data-testid="stHeader"] {
    background: transparent;
}

h1, h2, h3, h4, p, label, span {
    font-family: 'Inter', sans-serif;
}

h1 {
    font-weight: 900 !important;
    letter-spacing: -1.5px;
}

h2, h3 {
    font-weight: 750 !important;
}

.hero {
    background: linear-gradient(120deg, #202f54, #17253e 60%, #183c4c);
    border: 1px solid #40547b;
    border-radius: 22px;
    padding: 34px;
    margin-bottom: 24px;
    box-shadow: 0 12px 40px #00000025;
}

.hero-tag {
    color: #67e3dc;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
}

.hero-title {
    color: #ffffff;
    font-size: 43px;
    font-weight: 900;
    margin: 10px 0;
}

.hero-description {
    color: #c1cee4;
    font-size: 15px;
    line-height: 1.8;
}

.section-tag {
    color: #8294ff;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.8px;
}

.feature-card {
    background: linear-gradient(145deg, #192640, #121d31);
    border: 1px solid #2b3c58;
    border-radius: 17px;
    padding: 22px;
    min-height: 155px;
    margin-bottom: 12px;
    transition: 0.2s;
}

.feature-card:hover {
    border-color: #8294ff;
    background: #1c2b47;
}

.feature-icon {
    font-size: 27px;
}

.feature-title {
    color: #ffffff;
    font-weight: 800;
    font-size: 17px;
    margin: 12px 0 7px;
}

.feature-description {
    color: #a9b8d0;
    font-size: 12px;
    line-height: 1.7;
}

.result-card {
    background: linear-gradient(110deg, #1b3451, #192942);
    border: 1px solid #416187;
    border-radius: 17px;
    padding: 23px;
    margin: 15px 0;
}

.result-label {
    color: #91a9c8;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.5px;
}

.result-number {
    color: #63e3dc;
    font-size: 32px;
    font-weight: 900;
    margin-top: 9px;
    overflow-wrap: anywhere;
}

div[data-testid="stMetric"] {
    background: #17243a;
    border: 1px solid #30415f;
    border-radius: 15px;
    padding: 17px;
}

div[data-testid="stMetricLabel"] {
    color: #b1bfd6;
}

div[data-testid="stMetricValue"] {
    color: #6ee0d9;
    font-weight: 800;
}

div.stButton > button {
    background: linear-gradient(110deg, #7489ff, #39bfc7);
    color: white;
    border: 0;
    border-radius: 10px;
    font-weight: 750;
    min-height: 43px;
    transition: 0.2s;
}

div.stButton > button:hover {
    filter: brightness(1.15);
    border: 1px solid #a9d9ff;
}

.stTextInput input, .stTextArea textarea,
.stNumberInput input {
    background: #17243a !important;
    color: white !important;
    border: 1px solid #354967 !important;
    border-radius: 9px !important;
}

[data-baseweb="select"] > div {
    background: #17243a;
    border-color: #354967;
}

.stTabs [data-baseweb="tab"] {
    color: #b6c5dd;
    font-weight: 700;
}

.stTabs [aria-selected="true"] {
    color: #8294ff !important;
}

hr {
    border-color: #30415f;
}

div[data-testid="stExpander"] {
    background: #17243a;
    border: 1px solid #30415f;
    border-radius: 12px;
}

footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)

# ============================================================
# SESSION STATE
# ============================================================

if "history" not in st.session_state:
    st.session_state.history = []

def save_history(module, expression, result):
    st.session_state.history.insert(0, {
        "Date": datetime.now().strftime("%Y-%m-%d"),
        "Time": datetime.now().strftime("%H:%M:%S"),
        "Module": module,
        "Expression": str(expression),
        "Result": str(result)
    })
    st.session_state.history = st.session_state.history[:500]

def result_card(value, label="CALCULATED RESULT"):
    st.markdown(f"""
    <div class="result-card">
        <div class="result-label">{label}</div>
        <div class="result-number">{value}</div>
    </div>
    """, unsafe_allow_html=True)

def safe_math(expression):
    """Parse mathematical expressions without Python eval."""
    expression = expression.strip().replace("^", "**")

    if not expression:
        raise ValueError("Please enter an expression.")

    if len(expression) > 250:
        raise ValueError("Expression is too long.")

    if not re.fullmatch(r"[0-9a-zA-Z_+\-*/().,\s]+", expression):
        raise ValueError("Invalid characters in expression.")

    functions = {
        "sqrt": sp.sqrt,
        "sin": sp.sin,
        "cos": sp.cos,
        "tan": sp.tan,
        "asin": sp.asin,
        "acos": sp.acos,
        "atan": sp.atan,
        "log": sp.log,
        "ln": sp.log,
        "exp": sp.exp,
        "abs": sp.Abs,
        "pi": sp.pi,
        "e": sp.E,
        "factorial": sp.factorial
    }

    return sp.sympify(expression, locals=functions)

def valid_number(value):
    return math.isfinite(float(value))

def parse_matrix(value):
    try:
        data = ast.literal_eval(value)
        matrix = sp.Matrix(data)
        if not matrix.rows or not matrix.cols:
            raise ValueError("Empty matrix.")
        if matrix.rows > 15 or matrix.cols > 15:
            raise ValueError("Maximum matrix size is 15 × 15.")
        if matrix.rows != len(data) or any(len(row) != matrix.cols for row in data):
            raise ValueError("All matrix rows must have equal length.")
        return matrix
    except Exception as error:
        raise ValueError(f"Invalid matrix: {error}")

# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:
    st.markdown("""
    <div style="padding:12px 5px 20px">
        <div style="font-size:30px">🧮</div>
        <div style="font-size:23px;font-weight:900;color:white">
            Calculator <span style="color:#8294ff">AI</span>
        </div>
        <div style="font-size:10px;letter-spacing:2px;color:#9cacc8">
            SMART MATH STUDIO
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    pages = [
        "🏠 Dashboard",
        "🧮 Smart Calculator",
        "📐 Algebra Solver",
        "📊 Statistics Lab",
        "🔢 Matrix Studio",
        "📈 Function Graphing",
        "📏 Geometry",
        "💰 Finance",
        "📜 History",
        "ℹ️ About"
    ]

    page = st.radio(
        "MAIN MENU",
        pages,
        label_visibility="visible"
    )

    st.divider()

    st.markdown("### SYSTEM STATUS")
    st.success("Mathematical Engine Online")

    st.markdown("""
    <div style="font-size:11px;color:#9cacc8;line-height:2">
    Python Mathematical Engine<br>
    SymPy Symbolic Computing<br>
    Plotly Visualization<br>
    Session-based History
    </div>
    """, unsafe_allow_html=True)

# ============================================================
# HEADER FUNCTION
# ============================================================

def page_header(tag, title, description):
    st.markdown(f"""
    <div style="margin-bottom:25px">
        <div class="section-tag">{tag}</div>
        <h1 style="font-size:32px;margin:7px 0">{title}</h1>
        <p style="color:#aab9d1">{description}</p>
    </div>
    """, unsafe_allow_html=True)

# ============================================================
# DASHBOARD
# ============================================================

if page == "🏠 Dashboard":

    st.markdown("""
    <div class="hero">
        <div class="hero-tag">WELCOME TO YOUR MATHEMATICAL WORKSPACE</div>
        <div class="hero-title">Calculator AI</div>
        <div class="hero-description">
            A modern mathematical assistant designed to solve equations,
            perform calculations, analyze data and visualize functions.
            <br><br>
            <b>Calculate smarter. Understand better.</b>
        </div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Calculations", len(st.session_state.history))
    c2.metric("Available Modules", "8")
    c3.metric("System Status", "Online")

    st.markdown("## Explore Your Workspace")

    features = [
        ("🧮", "Smart Calculator", "Scientific calculations and mathematical expressions."),
        ("📐", "Algebra Solver", "Equations, derivatives, integrals and factorization."),
        ("📊", "Statistics Lab", "Descriptive statistics and data visualization."),
        ("🔢", "Matrix Studio", "Matrix arithmetic, inverse, determinant and eigenvalues."),
        ("📈", "Function Graphing", "Interactive mathematical function visualization."),
        ("📏", "Geometry", "Geometric measurements and formulas."),
        ("💰", "Finance", "Interest, loan EMI, ROI and savings."),
        ("📜", "History", "Review and export previous calculations.")
    ]

    for start in range(0, len(features), 4):
        cols = st.columns(4)
        for col, item in zip(cols, features[start:start+4]):
            with col:
                st.markdown(f"""
                <div class="feature-card">
                    <div class="feature-icon">{item[0]}</div>
                    <div class="feature-title">{item[1]}</div>
                    <div class="feature-description">{item[2]}</div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("## Recent Calculations")

    if st.session_state.history:
        st.dataframe(
            pd.DataFrame(st.session_state.history[:5]),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Your calculations will appear here.")

# ============================================================
# SMART CALCULATOR
# ============================================================

elif page == "🧮 Smart Calculator":

    page_header(
        "MATHEMATICAL ENGINE",
        "Smart Calculator",
        "Evaluate expressions with an intelligent symbolic mathematics engine."
    )

    st.markdown("### Enter Mathematical Expression")

    expression = st.text_input(
        "Expression",
        placeholder="Example: sqrt(144) + 2^5 + sin(pi/2)",
        key="calc_expression"
    )

    col1, col2, col3 = st.columns([2, 2, 1])

    with col1:
        calculate = st.button("⚡ Calculate", use_container_width=True)

    with col2:
        simplify = st.button("✨ Simplify", use_container_width=True)

    with col3:
        st.button(
            "Clear",
            use_container_width=True,
            on_click=lambda: st.session_state.update(calc_expression="")
        )

    if calculate or simplify:
        try:
            parsed = safe_math(expression)

            if simplify:
                answer = sp.simplify(parsed)
            else:
                answer = sp.N(parsed)

            if answer.has(sp.zoo, sp.nan, sp.oo, -sp.oo):
                raise ValueError("Undefined mathematical result.")

            result_card(sp.sstr(answer))

            st.markdown("### Mathematical Representation")
            st.latex(sp.latex(parsed))

            if simplify:
                st.markdown("### Simplified Expression")
                st.latex(sp.latex(answer))

            add_description = (
                f"Input: {expression}\nResult: {answer}"
            )

            st.success("Calculation completed successfully.")
            save_history("Smart Calculator", expression, answer)

        except Exception as error:
            st.error(f"Calculation error: {error}")

    st.divider()
    st.markdown("### Supported Operations")

    st.code("""
Addition:           10 + 20
Multiplication:     5 * 8
Power:              2^5
Square root:        sqrt(144)
Trigonometry:       sin(pi/2)
Logarithm:          log(100, 10)
Factorial:          factorial(5)
Exponential:        exp(2)
    """)

# ============================================================
# ALGEBRA
# ============================================================

elif page == "📐 Algebra Solver":

    page_header(
        "SYMBOLIC MATHEMATICS",
        "Algebra Solver",
        "Solve equations and explore mathematical expressions."
    )

    operation = st.selectbox(
        "Choose an operation",
        [
            "Linear / Polynomial Equation",
            "Simplification",
            "Expansion",
            "Factorization",
            "Differentiation",
            "Integration",
            "Quadratic Equation",
            "Simultaneous Equations"
        ]
    )

    x, y = sp.symbols("x y")

    if operation == "Linear / Polynomial Equation":

        equation = st.text_input("Enter equation", "x^2 + 5*x + 6 = 0")

        if st.button("Solve Equation"):
            try:
                left, right = equation.replace("^", "**").split("=")
                expr = sp.sympify(left) - sp.sympify(right)
                symbols = sorted(expr.free_symbols, key=str)

                if not symbols:
                    raise ValueError("Equation must contain a variable.")

                solutions = sp.solve(expr, symbols[0])

                st.markdown("### Solution")
                if solutions:
                    for solution in solutions:
                        st.latex(f"{sp.latex(symbols[0])} = {sp.latex(solution)}")
                else:
                    st.info("No symbolic solutions found.")

                save_history("Algebra", equation, solutions)

            except Exception as error:
                st.error(str(error))

    elif operation in ["Simplification", "Expansion", "Factorization"]:

        expression = st.text_input("Expression", "x^2 + 5*x + 6")

        if st.button("Process Expression"):
            try:
                parsed = safe_math(expression)

                if operation == "Simplification":
                    answer = sp.simplify(parsed)
                elif operation == "Expansion":
                    answer = sp.expand(parsed)
                else:
                    answer = sp.factor(parsed)

                result_card(sp.sstr(answer))
                st.latex(sp.latex(answer))
                save_history("Algebra", expression, answer)

            except Exception as error:
                st.error(str(error))

    elif operation in ["Differentiation", "Integration"]:

        expression = st.text_input("Enter function", "x^3 + 2*x")

        if st.button("Calculate"):
            try:
                parsed = safe_math(expression)

                answer = (
                    sp.diff(parsed, x)
                    if operation == "Differentiation"
                    else sp.integrate(parsed, x)
                )

                result_card(sp.sstr(answer))
                st.latex(sp.latex(answer))
                save_history("Algebra", operation, answer)

            except Exception as error:
                st.error(str(error))

    elif operation == "Quadratic Equation":

        a, b, c = st.columns(3)

        A = a.number_input("Coefficient a", value=1.0)
        B = b.number_input("Coefficient b", value=5.0)
        C = c.number_input("Coefficient c", value=6.0)

        if st.button("Find Roots"):
            if A == 0:
                st.error("Coefficient a must not be zero.")
            else:
                discriminant = B**2 - 4*A*C
                roots = sp.solve(A*x**2 + B*x + C, x)

                st.metric("Discriminant", discriminant)

                for i, root in enumerate(roots):
                    st.latex(f"x_{i+1} = {sp.latex(root)}")

                save_history("Quadratic", f"{A}x² + {B}x + {C}", roots)

    elif operation == "Simultaneous Equations":

        eq1 = st.text_input("Equation 1", "2*x + y - 10")
        eq2 = st.text_input("Equation 2", "x - y - 2")

        if st.button("Solve System"):
            try:
                e1 = safe_math(eq1)
                e2 = safe_math(eq2)

                answer = sp.solve([e1, e2], (x, y))

                if answer:
                    st.write(answer)
                    for variable, value in answer.items():
                        st.latex(f"{sp.latex(variable)} = {sp.latex(value)}")
                    save_history("Algebra", "Simultaneous equations", answer)
                else:
                    st.info("No unique solution found.")

            except Exception as error:
                st.error(str(error))

# ============================================================
# STATISTICS
# ============================================================

elif page == "📊 Statistics Lab":

    page_header(
        "DATA SCIENCE",
        "Statistics Laboratory",
        "Explore datasets through descriptive statistics and interactive charts."
    )

    uploaded = st.file_uploader("Upload CSV file", type=["csv"])

    if uploaded:
        try:
            df = pd.read_csv(uploaded)
            columns = df.select_dtypes(include=np.number).columns.tolist()

            if columns:
                selected = st.selectbox("Select numerical column", columns)
                values = pd.to_numeric(df[selected], errors="coerce").dropna().to_numpy(dtype=float)
            else:
                values = np.array([])
                st.warning("No numerical columns available.")

        except Exception as error:
            st.error(f"File error: {error}")
            values = np.array([])

    else:
        raw = st.text_area(
            "Enter values separated by commas",
            "10, 20, 20, 30, 40, 50"
        )

        try:
            values = np.array([
                float(v) for v in re.split(r"[,;\s]+", raw.strip()) if v
            ])
        except Exception:
            values = np.array([])

    if st.button("Analyze Dataset"):
        if len(values) == 0 or not np.isfinite(values).all():
            st.error("Please enter valid finite numerical data.")
        else:
            mean = np.mean(values)
            median = np.median(values)
            variance = np.var(values, ddof=1) if len(values) > 1 else 0
            std = np.std(values, ddof=1) if len(values) > 1 else 0

            counts = pd.Series(values).value_counts()
            mode = counts[counts == counts.max()].index.tolist()

            cols = st.columns(4)
            cols[0].metric("Mean", f"{mean:.3f}")
            cols[1].metric("Median", f"{median:.3f}")
            cols[2].metric("Count", len(values))
            cols[3].metric("Range", f"{np.ptp(values):.3f}")

            cols = st.columns(4)
            cols[0].metric("Minimum", f"{np.min(values):.3f}")
            cols[1].metric("Maximum", f"{np.max(values):.3f}")
            cols[2].metric("Variance", f"{variance:.3f}")
            cols[3].metric("Std Deviation", f"{std:.3f}")

            st.markdown("### Additional Statistics")
            st.write("Mode:", ", ".join(map(str, mode)))
            st.write("Q1:", np.percentile(values, 25))
            st.write("Q3:", np.percentile(values, 75))

            col1, col2 = st.columns(2)

            with col1:
                fig = px.histogram(
                    x=values,
                    nbins=20,
                    title="Distribution Histogram"
                )
                fig.update_layout(template="plotly_dark")
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                fig = px.box(x=values, title="Statistical Box Plot")
                fig.update_layout(template="plotly_dark")
                st.plotly_chart(fig, use_container_width=True)

            save_history("Statistics", values.tolist(), f"Mean: {mean:.3f}")

# ============================================================
# MATRIX STUDIO
# ============================================================

elif page == "🔢 Matrix Studio":

    page_header(
        "LINEAR ALGEBRA",
        "Matrix Studio",
        "Perform matrix operations with symbolic precision."
    )

    operation = st.selectbox(
        "Select operation",
        [
            "Addition",
            "Subtraction",
            "Multiplication",
            "Transpose",
            "Determinant",
            "Inverse",
            "Rank",
            "Eigenvalues"
        ]
    )

    matrix_a = st.text_area("Matrix A", "[[1, 2], [3, 4]]")

    matrix_b = st.text_area(
        "Matrix B",
        "[[5, 6], [7, 8]]",
        disabled=operation not in ["Addition", "Subtraction", "Multiplication"]
    )

    if st.button("Calculate Matrix"):
        try:
            A = parse_matrix(matrix_a)

            if operation in ["Addition", "Subtraction", "Multiplication"]:
                B = parse_matrix(matrix_b)

                if operation == "Addition":
                    answer = A + B
                elif operation == "Subtraction":
                    answer = A - B
                else:
                    answer = A * B

            elif operation == "Transpose":
                answer = A.T

            elif operation == "Determinant":
                if A.rows != A.cols:
                    raise ValueError("Matrix must be square.")
                answer = A.det()

            elif operation == "Inverse":
                if A.rows != A.cols:
                    raise ValueError("Matrix must be square.")
                if A.det() == 0:
                    raise ValueError("Matrix is singular.")
                answer = A.inv()

            elif operation == "Rank":
                answer = A.rank()

            else:
                if A.rows != A.cols:
                    raise ValueError("Matrix must be square.")
                answer = A.eigenvals()

            result_card(sp.sstr(answer))

            if isinstance(answer, sp.MatrixBase):
                st.latex(sp.latex(answer))

            save_history("Matrix", operation, answer)

        except Exception as error:
            st.error(str(error))

# ============================================================
# GRAPHING
# ============================================================

elif page == "📈 Function Graphing":

    page_header(
        "MATHEMATICAL VISUALIZATION",
        "Function Graphing Studio",
        "Plot multiple mathematical functions with interactive charts."
    )

    functions = st.text_area(
        "Enter functions, one per line",
        "x**2\nsin(x)\ncos(x)"
    )

    c1, c2 = st.columns(2)

    xmin = c1.number_input("X Minimum", value=-10.0)
    xmax = c2.number_input("X Maximum", value=10.0)

    if st.button("Generate Visualization"):
        try:
            if xmin >= xmax:
                raise ValueError("Minimum must be smaller than maximum.")

            x = sp.symbols("x")
            x_values = np.linspace(xmin, xmax, 600)

            fig = go.Figure()
            entries = [f.strip() for f in functions.splitlines() if f.strip()]

            if not entries:
                raise ValueError("Enter at least one function.")

            for function in entries:
                parsed = safe_math(function)

                if parsed.free_symbols - {x}:
                    raise ValueError("Only x is supported as a graph variable.")

                fn = sp.lambdify(x, parsed, modules=["numpy"])

                with np.errstate(all="ignore"):
                    y_values = np.asarray(fn(x_values))

                if y_values.ndim == 0:
                    y_values = np.full_like(x_values, float(y_values))

                if y_values.shape != x_values.shape:
                    raise ValueError("Invalid graph output.")

                y_values = np.asarray(y_values, dtype=float)
                y_values[~np.isfinite(y_values)] = np.nan

                fig.add_trace(go.Scatter(
                    x=x_values,
                    y=y_values,
                    mode="lines",
                    name=f"y = {function}"
                ))

            fig.update_layout(
                title="Mathematical Function Analysis",
                xaxis_title="X Axis",
                yaxis_title="Y Axis",
                template="plotly_dark",
                hovermode="x unified",
                height=520
            )

            st.plotly_chart(fig, use_container_width=True)

        except Exception as error:
            st.error(f"Graph error: {error}")

# ============================================================
# GEOMETRY
# ============================================================

elif page == "📏 Geometry":

    page_header(
        "GEOMETRIC MATHEMATICS",
        "Geometry Calculator",
        "Calculate measurements for common two-dimensional and three-dimensional shapes."
    )

    shape = st.selectbox(
        "Choose shape",
        ["Circle", "Rectangle", "Square", "Triangle", "Sphere", "Cylinder"]
    )

    if shape == "Circle":

        r = st.number_input("Radius", min_value=0.0, value=5.0)

        if st.button("Calculate Circle"):
            area = math.pi*r**2
            circumference = 2*math.pi*r

            st.metric("Area", f"{area:.4f}")
            st.metric("Circumference", f"{circumference:.4f}")
            st.latex(r"A=\pi r^2")
            st.latex(r"C=2\pi r")
            save_history("Geometry", "Circle", area)

    elif shape == "Rectangle":

        length = st.number_input("Length", min_value=0.0, value=10.0)
        width = st.number_input("Width", min_value=0.0, value=5.0)

        if st.button("Calculate Rectangle"):
            area = length*width
            perimeter = 2*(length+width)

            st.metric("Area", area)
            st.metric("Perimeter", perimeter)
            st.latex(r"A=l\times w")
            save_history("Geometry", "Rectangle", area)

    elif shape == "Square":

        side = st.number_input("Side", min_value=0.0, value=5.0)

        if st.button("Calculate Square"):
            st.metric("Area", side**2)
            st.metric("Perimeter", 4*side)
            st.latex(r"A=s^2")
            save_history("Geometry", "Square", side**2)

    elif shape == "Triangle":

        base = st.number_input("Base", min_value=0.0, value=10.0)
        height = st.number_input("Height", min_value=0.0, value=5.0)

        if st.button("Calculate Triangle"):
            area = 0.5*base*height

            st.metric("Area", area)
            st.latex(r"A=\frac{1}{2}bh")
            save_history("Geometry", "Triangle", area)

    elif shape == "Sphere":

        r = st.number_input("Radius", min_value=0.0, value=5.0)

        if st.button("Calculate Sphere"):
            volume = 4/3*math.pi*r**3
            surface = 4*math.pi*r**2

            st.metric("Volume", f"{volume:.4f}")
            st.metric("Surface Area", f"{surface:.4f}")
            save_history("Geometry", "Sphere", volume)

    elif shape == "Cylinder":

        r = st.number_input("Radius", min_value=0.0, value=5.0)
        h = st.number_input("Height", min_value=0.0, value=10.0)

        if st.button("Calculate Cylinder"):
            volume = math.pi*r**2*h
            surface = 2*math.pi*r*(r+h)

            st.metric("Volume", f"{volume:.4f}")
            st.metric("Total Surface Area", f"{surface:.4f}")
            save_history("Geometry", "Cylinder", volume)

# ============================================================
# FINANCE
# ============================================================

elif page == "💰 Finance":

    page_header(
        "FINANCIAL MATHEMATICS",
        "Finance Calculator",
        "Calculate interest, loan payments, investment returns and savings."
    )

    operation = st.selectbox(
        "Financial calculator",
        [
            "Simple Interest",
            "Compound Interest",
            "Loan EMI",
            "ROI",
            "Future Savings"
        ]
    )

    if operation in ["Simple Interest", "Compound Interest"]:

        P = st.number_input("Principal", min_value=0.0, value=10000.0)
        R = st.number_input("Annual Rate (%)", min_value=0.0, value=5.0)
        T = st.number_input("Time (Years)", min_value=0.0, value=2.0)

        if operation == "Compound Interest":
            n = st.selectbox("Compounding frequency", [1, 2, 4, 12, 365])

        if st.button("Calculate Financial Result"):

            if operation == "Simple Interest":
                interest = P*R*T/100
                total = P+interest
                st.latex(r"SI=\frac{P\times R\times T}{100}")

            else:
                total = P*(1+R/(100*n))**(n*T)
                interest = total-P
                st.latex(r"A=P\left(1+\frac{r}{n}\right)^{nt}")

            st.metric("Interest Earned", f"{interest:,.2f}")
            st.metric("Total Amount", f"{total:,.2f}")
            save_history("Finance", operation, total)

    elif operation == "Loan EMI":

        P = st.number_input("Loan Amount", min_value=0.0, value=500000.0)
        R = st.number_input("Annual Interest (%)", min_value=0.0, value=8.0)
        months = st.number_input("Duration (Months)", min_value=1, value=60)

        if st.button("Calculate EMI"):

            r = R/1200

            if r == 0:
                emi = P/months
            else:
                emi = P*r*(1+r)**months/((1+r)**months-1)

            st.metric("Monthly EMI", f"{emi:,.2f}")
            st.metric("Total Payment", f"{emi*months:,.2f}")
            st.metric("Total Interest", f"{emi*months-P:,.2f}")

            save_history("Finance", "Loan EMI", emi)

    elif operation == "ROI":

        investment = st.number_input("Initial Investment", min_value=0.0, value=10000.0)
        final_value = st.number_input("Final Value", min_value=0.0, value=15000.0)

        if st.button("Calculate ROI"):

            if investment <= 0:
                st.error("Investment must be greater than zero.")
            else:
                roi = (final_value-investment)/investment*100
                st.metric("Return on Investment", f"{roi:.2f}%")
                save_history("Finance", "ROI", roi)

    elif operation == "Future Savings":

        monthly = st.number_input("Monthly Deposit", min_value=0.0, value=5000.0)
        rate = st.number_input("Annual Return (%)", min_value=0.0, value=6.0)
        months = st.number_input("Number of Months", min_value=1, value=24)

        if st.button("Calculate Savings"):

            r = rate/1200

            if r == 0:
                total = monthly*months
            else:
                total = monthly*((1+r)**months-1)/r

            st.metric("Future Value", f"{total:,.2f}")
            st.metric("Total Deposits", f"{monthly*months:,.2f}")
            st.metric("Estimated Growth", f"{total-monthly*months:,.2f}")

            save_history("Finance", "Future Savings", total)

# ============================================================
# HISTORY
# ============================================================

elif page == "📜 History":

    page_header(
        "ACTIVITY CENTER",
        "Calculation History",
        "Review, track and export your mathematical activity."
    )

    st.metric("Total Recorded Calculations", len(st.session_state.history))

    if st.session_state.history:

        history_df = pd.DataFrame(st.session_state.history)

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "📥 Download Calculation Report",
            data=history_df.to_csv(index=False).encode("utf-8"),
            file_name="calculator_ai_history.csv",
            mime="text/csv"
        )

        if st.button("Clear All History"):
            st.session_state.history = []
            st.rerun()

    else:
        st.info("No calculations recorded yet. Start using Calculator AI!")

# ============================================================
# ABOUT
# ============================================================

elif page == "ℹ️ About":

    page_header(
        "APPLICATION INFORMATION",
        "About Calculator AI",
        "A modern mathematical workspace for students and professionals."
    )

    st.markdown("""
    <div class="hero">
        <div class="hero-tag">SMART MATHEMATICAL PLATFORM</div>
        <div class="hero-title">Calculator AI</div>
        <div class="hero-description">
            Calculator AI combines mathematical computing, data analysis,
            symbolic algebra and interactive visualization in one workspace.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Technology Architecture")

    technology = pd.DataFrame({
        "Technology": ["Python", "Streamlit", "SymPy", "NumPy", "Pandas", "Plotly"],
        "Purpose": [
            "Core programming",
            "Web application",
            "Symbolic mathematics",
            "Numerical calculations",
            "Data processing",
            "Interactive visualization"
        ]
    })

    st.dataframe(technology, use_container_width=True, hide_index=True)

    st.markdown("### Available Capabilities")

    st.write("""
    - Scientific mathematical calculations
    - Algebraic equation solving
    - Differentiation and integration
    - Descriptive statistics
    - Matrix operations
    - Mathematical graph visualization
    - Geometric calculations
    - Financial calculations
    - Calculation history and CSV export
    """)

    st.info(
        "The core application uses a deterministic mathematical engine. "
        "It does not require an external AI API key."
    )

# ============================================================
# GLOBAL FOOTER
# ============================================================

st.divider()

st.markdown("""
<div style="text-align:center;padding:15px 0 5px">
    <div style="font-weight:800;color:#dce6ff;font-size:15px">
        🧮 CALCULATOR AI
    </div>
    <div style="color:#91a3c2;font-size:11px;margin-top:7px">
        INTELLIGENT MATHEMATICAL ASSISTANT
    </div>
    <div style="color:#7184a5;font-size:10px;margin-top:8px">
        Built with Python • Streamlit • SymPy • NumPy • Plotly
    </div>
</div>
""", unsafe_allow_html=True)
