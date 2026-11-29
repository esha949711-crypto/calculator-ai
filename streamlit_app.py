
import streamlit as st
import sympy as sp
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import math
import re
from datetime import datetime
from scipy import stats

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Calculator AI | Mathematical Assistant",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# PROFESSIONAL STYLING
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #0b1020;
    --panel: #151d32;
    --accent: #7c8cff;
    --cyan: #35d5d0;
    --text: #f1f5ff;
    --muted: #a6b2ca;
}

.stApp {
    background: radial-gradient(ellipse at top left, #18264a 0%, #0b1020 55%);
    color: var(--text);
    font-family: 'Inter', sans-serif;
}

header[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: #10182b;
    border-right: 1px solid #273451;
}

h1, h2, h3, p, label {
    color: var(--text) !important;
}

.hero {
    padding: 30px;
    border-radius: 20px;
    background: linear-gradient(120deg, #202e55, #17213a);
    border: 1px solid #35466f;
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 38px;
    font-weight: 800;
    margin-bottom: 8px;
}

.hero p {
    color: #bdc9e2 !important;
}

.metric-card {
    background: #17223b;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #304263;
    min-height: 110px;
}

.metric-label {
    color: #a6b2ca;
    font-size: 13px;
}

.metric-value {
    font-size: 27px;
    font-weight: 800;
    color: #70e0dc;
}

.result-card {
    background: linear-gradient(120deg, #1d3150, #182540);
    border: 1px solid #45618b;
    padding: 22px;
    border-radius: 16px;
    margin: 15px 0;
}

.result-value {
    font-size: 30px;
    color: #70e0dc;
    font-weight: 800;
}

.section-label {
    color: #7c8cff;
    font-weight: 700;
    letter-spacing: 2px;
    font-size: 12px;
}

div.stButton > button {
    background: linear-gradient(110deg, #697cff, #36bfc9);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    min-height: 42px;
}

div.stButton > button:hover {
    border: 1px solid #a6c9ff;
    color: white;
    filter: brightness(1.12);
}

div[data-testid="stMetric"] {
    background: #17223b;
    border: 1px solid #304263;
    border-radius: 12px;
    padding: 15px;
}

.stTextInput input, .stNumberInput input,
.stTextArea textarea, .stSelectbox div[data-baseweb="select"] {
    background-color: #17223b !important;
    color: white !important;
}

hr {
    border-color: #304263;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# SESSION STATE
# =========================================================

if "history" not in st.session_state:
    st.session_state.history = []

if "total_calculations" not in st.session_state:
    st.session_state.total_calculations = 0

if "expression_input" not in st.session_state:
    st.session_state.expression_input = ""

def add_history(module, expression, result):
    st.session_state.history.insert(0, {
        "Time": datetime.now().strftime("%H:%M:%S"),
        "Module": module,
        "Expression": str(expression),
        "Result": str(result)
    })
    st.session_state.total_calculations += 1

def show_result(result, title="Result"):
    st.markdown(f"""
    <div class="result-card">
        <div class="section-label">{title.upper()}</div>
        <div class="result-value">{result}</div>
    </div>
    """, unsafe_allow_html=True)

def safe_expression(expression):
    expression = expression.strip().replace("^", "**")
    if not expression:
        raise ValueError("Please enter an expression.")

    if len(expression) > 300:
        raise ValueError("Expression is too long.")

    if not re.fullmatch(r"[0-9a-zA-Z_+\-*/().,\s^]+", expression):
        raise ValueError("Unsupported characters in expression.")

    local_dict = {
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

    return sp.sympify(expression, locals=local_dict)

def numeric_data(value):
    values = re.split(r"[,;\s]+", value.strip())
    return [float(x) for x in values if x]

# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

st.sidebar.markdown("## 🧮 Calculator AI")
st.sidebar.caption("INTELLIGENT MATHEMATICAL ASSISTANT")
st.sidebar.divider()

pages = [
    "🏠 Dashboard",
    "🧮 AI Calculator",
    "📐 Algebra",
    "📊 Statistics",
    "🔢 Matrix Calculator",
    "📈 Graphing",
    "📏 Geometry",
    "💰 Finance",
    "📜 History",
    "ℹ️ About"
]

page = st.sidebar.radio("NAVIGATION", pages)

st.sidebar.divider()
st.sidebar.markdown("### ✨ System Status")
st.sidebar.success("Mathematical Engine Active")
st.sidebar.caption("Powered by Python + SymPy")
st.sidebar.caption("Version 1.0.0")

# =========================================================
# DASHBOARD
# =========================================================

if page == "🏠 Dashboard":

    st.markdown("""
    <div class="hero">
        <div class="section-label">INTELLIGENT MATHEMATICAL PLATFORM</div>
        <h1>Calculator AI</h1>
        <p>Solve. Understand. Calculate. Visualize.</p>
        <p>Your intelligent mathematical assistant for everyday calculations
        and advanced mathematical operations.</p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric("Total Calculations", st.session_state.total_calculations)

    with c2:
        st.metric("Mathematical Modules", "8")

    with c3:
        st.metric("Engine Status", "Active")

    st.markdown("### Explore Mathematical Tools")

    tools = [
        ("🧮", "AI Calculator", "Evaluate mathematical expressions."),
        ("📐", "Algebra", "Solve equations and derivatives."),
        ("📊", "Statistics", "Analyze numerical datasets."),
        ("🔢", "Matrix", "Perform advanced matrix operations."),
        ("📈", "Graphing", "Visualize mathematical functions."),
        ("📏", "Geometry", "Calculate shapes and dimensions.")
    ]

    for row in range(2):
        cols = st.columns(3)
        for col, item in zip(cols, tools[row * 3:(row + 1) * 3]):
            with col:
                st.markdown(f"""
                <div class="metric-card">
                    <h2>{item[0]}</h2>
                    <h4>{item[1]}</h4>
                    <p style="color:#a6b2ca">{item[2]}</p>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("### Recent Activity")

    if st.session_state.history:
        st.dataframe(
            pd.DataFrame(st.session_state.history[:5]),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Your recent calculations will appear here.")

# =========================================================
# AI CALCULATOR
# =========================================================

elif page == "🧮 AI Calculator":

    st.markdown("## 🧮 Intelligent Calculator")
    st.caption("Enter a mathematical expression and calculate its result.")

    st.markdown("### Mathematical Expression")

    expression = st.text_input(
        "Enter expression",
        placeholder="Example: sqrt(25) + 2^5 + sin(pi/2)",
        key="main_expression"
    )

    col1, col2 = st.columns([1, 1])

    with col1:
        calculate = st.button("⚡ Calculate Result", use_container_width=True)

    with col2:
        simplify = st.button("✨ Simplify Expression", use_container_width=True)

    if calculate or simplify:
        try:
            parsed = safe_expression(expression)

            result = sp.simplify(parsed) if simplify else sp.N(parsed)

            if result.has(sp.zoo, sp.nan, sp.oo, -sp.oo):
                raise ValueError("The expression has an undefined result.")

            show_result(sp.sstr(result))

            st.markdown("### Mathematical Explanation")
            st.latex(sp.latex(parsed))
            st.write("The expression was parsed and evaluated using the SymPy mathematical engine.")

            add_history("AI Calculator", expression, result)

        except Exception as error:
            st.error(f"Unable to calculate: {error}")

    st.divider()
    st.markdown("### Quick Reference")

    examples = [
        "sqrt(144)",
        "2^10",
        "sin(pi/2)",
        "log(100, 10)",
        "factorial(5)",
        "sqrt(25) + 10"
    ]

    cols = st.columns(3)
    for i, example in enumerate(examples):
        with cols[i % 3]:
            if st.button(example, key=f"example_{i}", use_container_width=True):
                try:
                    result = sp.N(safe_expression(example))
                    show_result(sp.sstr(result))
                    add_history("AI Calculator", example, result)
                except Exception as error:
                    st.error(str(error))

    st.info("Note: This version uses a deterministic mathematical engine, not an external conversational AI API.")

# =========================================================
# ALGEBRA
# =========================================================

elif page == "📐 Algebra":

    st.markdown("## 📐 Algebra & Equation Solver")

    operation = st.selectbox(
        "Select operation",
        [
            "Solve Equation",
            "Simplify",
            "Expand",
            "Factorize",
            "Derivative",
            "Integration",
            "Solve Quadratic Equation"
        ]
    )

    x = sp.symbols("x")

    if operation == "Solve Equation":
        equation = st.text_input("Enter equation", "x^2 + 5*x + 6 = 0")

        if st.button("Solve Equation"):
            try:
                left, right = equation.replace("^", "**").split("=")
                result = sp.solve(
                    sp.sympify(left) - sp.sympify(right), x
                )
                show_result(", ".join(map(str, result)))
                st.markdown("### Solution")
                for answer in result:
                    st.latex(f"x = {sp.latex(answer)}")
                add_history("Algebra", equation, result)
            except Exception as error:
                st.error(f"Invalid equation: {error}")

    elif operation in ["Simplify", "Expand", "Factorize"]:
        expression = st.text_input("Enter expression", "x^2 + 5*x + 6")

        if st.button("Perform Operation"):
            try:
                parsed = safe_expression(expression)

                if operation == "Simplify":
                    result = sp.simplify(parsed)
                elif operation == "Expand":
                    result = sp.expand(parsed)
                else:
                    result = sp.factor(parsed)

                show_result(sp.sstr(result))
                st.latex(sp.latex(result))
                add_history("Algebra", expression, result)

            except Exception as error:
                st.error(str(error))

    elif operation in ["Derivative", "Integration"]:
        expression = st.text_input("Enter function", "x^3 + 2*x")

        if st.button("Calculate"):
            try:
                parsed = safe_expression(expression)
                result = (
                    sp.diff(parsed, x)
                    if operation == "Derivative"
                    else sp.integrate(parsed, x)
                )

                show_result(sp.sstr(result))
                st.markdown("### Mathematical Form")
                st.latex(sp.latex(result))
                add_history("Algebra", expression, result)

            except Exception as error:
                st.error(str(error))

    elif operation == "Solve Quadratic Equation":

        c1, c2, c3 = st.columns(3)

        a = c1.number_input("Coefficient a", value=1.0)
        b = c2.number_input("Coefficient b", value=5.0)
        c = c3.number_input("Coefficient c", value=6.0)

        if st.button("Find Roots"):
            if a == 0:
                st.error("Coefficient a cannot be zero.")
            else:
                discriminant = b**2 - 4*a*c
                root1 = (-b + complex(discriminant)**0.5)/(2*a)
                root2 = (-b - complex(discriminant)**0.5)/(2*a)

                st.metric("Discriminant", discriminant)
                st.write(f"Root 1: {root1}")
                st.write(f"Root 2: {root2}")

                st.latex(r"x=\frac{-b\pm\sqrt{b^2-4ac}}{2a}")
                add_history("Quadratic", f"{a}x²+{b}x+{c}", f"{root1}, {root2}")

# =========================================================
# STATISTICS
# =========================================================

elif page == "📊 Statistics":

    st.markdown("## 📊 Statistical Analysis")
    st.caption("Analyze numerical datasets with descriptive statistics.")

    uploaded = st.file_uploader("Upload CSV dataset", type=["csv"])

    if uploaded:
        try:
            df = pd.read_csv(uploaded)
            numeric_columns = df.select_dtypes(include=np.number).columns.tolist()

            if numeric_columns:
                selected = st.selectbox("Select numerical column", numeric_columns)
                data = df[selected].dropna().tolist()
                values = np.array(data, dtype=float)
            else:
                values = np.array([])
                st.warning("No numerical columns found.")
        except Exception as error:
            st.error(f"Could not read CSV: {error}")
            values = np.array([])
    else:
        raw = st.text_area(
            "Enter numerical data separated by commas",
            "10, 20, 20, 30, 40, 50"
        )
        try:
            values = np.array(numeric_data(raw), dtype=float)
        except Exception:
            values = np.array([])

    if st.button("Analyze Dataset"):
        if len(values) == 0:
            st.error("Enter valid numerical data.")
        elif not np.isfinite(values).all():
            st.error("Dataset must contain only finite numbers.")
        else:
            mean = np.mean(values)
            median = np.median(values)
            mode_result = stats.mode(values, keepdims=True)
            mode = mode_result.mode[0]
            variance = np.var(values, ddof=1) if len(values) > 1 else 0
            std = np.std(values, ddof=1) if len(values) > 1 else 0

            cols = st.columns(4)
            cols[0].metric("Mean", f"{mean:.3f}")
            cols[1].metric("Median", f"{median:.3f}")
            cols[2].metric("Mode", f"{mode:.3f}")
            cols[3].metric("Count", len(values))

            cols = st.columns(4)
            cols[0].metric("Minimum", f"{np.min(values):.3f}")
            cols[1].metric("Maximum", f"{np.max(values):.3f}")
            cols[2].metric("Variance", f"{variance:.3f}")
            cols[3].metric("Std Deviation", f"{std:.3f}")

            fig = px.histogram(
                x=values,
                nbins=min(20, max(5, len(values))),
                title="Data Distribution"
            )
            fig.update_layout(template="plotly_dark")
            st.plotly_chart(fig, use_container_width=True)

            fig2 = px.box(x=values, title="Box Plot")
            fig2.update_layout(template="plotly_dark")
            st.plotly_chart(fig2, use_container_width=True)

            add_history("Statistics", str(values.tolist()), f"Mean: {mean:.3f}")

# =========================================================
# MATRIX CALCULATOR
# =========================================================

elif page == "🔢 Matrix Calculator":

    st.markdown("## 🔢 Matrix Operations")

    st.caption("Enter matrices using Python-style nested lists.")

    operation = st.selectbox(
        "Matrix operation",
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

    default_a = "[[1, 2], [3, 4]]"
    default_b = "[[5, 6], [7, 8]]"

    matrix_a = st.text_area("Matrix A", default_a)
    matrix_b = st.text_area(
        "Matrix B",
        default_b,
        disabled=operation in ["Transpose", "Determinant", "Inverse", "Rank", "Eigenvalues"]
    )

    if st.button("Calculate Matrix Result"):
        try:
            import ast

            A = sp.Matrix(ast.literal_eval(matrix_a))

            if A.rows == 0 or A.cols == 0 or A.rows > 20 or A.cols > 20:
                raise ValueError("Matrix dimensions must be between 1 and 20.")

            if operation in ["Addition", "Subtraction", "Multiplication"]:
                B = sp.Matrix(ast.literal_eval(matrix_b))

                if B.rows == 0 or B.cols == 0 or B.rows > 20 or B.cols > 20:
                    raise ValueError("Matrix dimensions must be between 1 and 20.")

                if operation == "Addition":
                    result = A + B
                elif operation == "Subtraction":
                    result = A - B
                else:
                    result = A * B

            elif operation == "Transpose":
                result = A.T

            elif operation == "Determinant":
                if A.rows != A.cols:
                    raise ValueError("Determinant requires a square matrix.")
                result = A.det()

            elif operation == "Inverse":
                if A.rows != A.cols:
                    raise ValueError("Inverse requires a square matrix.")
                if A.det() == 0:
                    raise ValueError("Matrix is singular and has no inverse.")
                result = A.inv()

            elif operation == "Rank":
                result = A.rank()

            else:
                if A.rows != A.cols:
                    raise ValueError("Eigenvalues require a square matrix.")
                result = A.eigenvals()

            show_result(str(result))
            st.markdown("### Mathematical Representation")

            if isinstance(result, sp.MatrixBase):
                st.latex(sp.latex(result))
            else:
                st.write(result)

            add_history("Matrix", operation, result)

        except Exception as error:
            st.error(f"Matrix operation failed: {error}")

# =========================================================
# GRAPHING
# =========================================================

elif page == "📈 Graphing":

    st.markdown("## 📈 Mathematical Function Plotter")

    functions = st.text_area(
        "Enter functions (one per line)",
        "x**2\nsin(x)\ncos(x)"
    )

    c1, c2 = st.columns(2)

    with c1:
        xmin = st.number_input("X Minimum", value=-10.0)

    with c2:
        xmax = st.number_input("X Maximum", value=10.0)

    if st.button("Generate Graph"):
        try:
            if xmin >= xmax:
                raise ValueError("X minimum must be smaller than X maximum.")

            x = sp.symbols("x")
            x_values = np.linspace(xmin, xmax, 600)

            fig = go.Figure()
            function_list = [
                f.strip() for f in functions.splitlines() if f.strip()
            ]

            if not function_list:
                raise ValueError("Enter at least one function.")

            for function in function_list:
                parsed = safe_expression(function)
                if parsed.free_symbols - {x}:
                    raise ValueError("Only the variable x is supported.")

                func = sp.lambdify(x, parsed, modules=["numpy"])
                with np.errstate(all="ignore"):
                    y_values = func(x_values)

                if np.isscalar(y_values):
                    y_values = np.full_like(x_values, float(y_values))

                y_values = np.asarray(y_values, dtype=float)

                if y_values.shape != x_values.shape:
                    raise ValueError("Unable to evaluate this function.")

                y_values[~np.isfinite(y_values)] = np.nan

                fig.add_trace(go.Scatter(
                    x=x_values,
                    y=y_values,
                    mode="lines",
                    name=f"y = {function}"
                ))

            fig.update_layout(
                title="Function Visualization",
                xaxis_title="X",
                yaxis_title="Y",
                template="plotly_dark",
                hovermode="x unified"
            )

            st.plotly_chart(fig, use_container_width=True)

        except Exception as error:
            st.error(f"Graph error: {error}")

# =========================================================
# GEOMETRY
# =========================================================

elif page == "📏 Geometry":

    st.markdown("## 📏 Geometry Calculator")

    shape = st.selectbox(
        "Select geometric shape",
        ["Circle", "Rectangle", "Square", "Triangle", "Sphere", "Cylinder"]
    )

    if shape == "Circle":
        radius = st.number_input("Radius", min_value=0.0, value=5.0)

        if st.button("Calculate Circle"):
            area = math.pi * radius**2
            circumference = 2 * math.pi * radius

            st.metric("Area", f"{area:.4f}")
            st.metric("Circumference", f"{circumference:.4f}")

            st.latex(r"A=\pi r^2")
            st.latex(r"C=2\pi r")

            add_history("Geometry", f"Circle r={radius}", area)

    elif shape == "Rectangle":
        length = st.number_input("Length", min_value=0.0, value=10.0)
        width = st.number_input("Width", min_value=0.0, value=5.0)

        if st.button("Calculate Rectangle"):
            area = length * width
            perimeter = 2 * (length + width)

            st.metric("Area", area)
            st.metric("Perimeter", perimeter)

            add_history("Geometry", "Rectangle", area)

    elif shape == "Square":
        side = st.number_input("Side", min_value=0.0, value=5.0)

        if st.button("Calculate Square"):
            st.metric("Area", side**2)
            st.metric("Perimeter", 4*side)
            add_history("Geometry", "Square", side**2)

    elif shape == "Triangle":
        base = st.number_input("Base", min_value=0.0, value=10.0)
        height = st.number_input("Height", min_value=0.0, value=5.0)

        if st.button("Calculate Triangle"):
            area = 0.5 * base * height
            st.metric("Area", area)
            st.latex(r"A=\frac{1}{2}bh")
            add_history("Geometry", "Triangle", area)

    elif shape == "Sphere":
        radius = st.number_input("Radius", min_value=0.0, value=5.0)

        if st.button("Calculate Sphere"):
            volume = 4/3 * math.pi * radius**3
            surface = 4 * math.pi * radius**2

            st.metric("Volume", f"{volume:.4f}")
            st.metric("Surface Area", f"{surface:.4f}")

            add_history("Geometry", "Sphere", volume)

    elif shape == "Cylinder":
        radius = st.number_input("Radius", min_value=0.0, value=5.0)
        height = st.number_input("Height", min_value=0.0, value=10.0)

        if st.button("Calculate Cylinder"):
            volume = math.pi * radius**2 * height
            surface = 2 * math.pi * radius * (radius + height)

            st.metric("Volume", f"{volume:.4f}")
            st.metric("Surface Area", f"{surface:.4f}")

            add_history("Geometry", "Cylinder", volume)

# =========================================================
# FINANCE
# =========================================================

elif page == "💰 Finance":

    st.markdown("## 💰 Financial Calculator")

    operation = st.selectbox(
        "Financial calculation",
        [
            "Simple Interest",
            "Compound Interest",
            "Loan EMI",
            "Return on Investment",
            "Future Savings"
        ]
    )

    if operation in ["Simple Interest", "Compound Interest"]:
        principal = st.number_input("Principal Amount", min_value=0.0, value=10000.0)
        rate = st.number_input("Annual Interest Rate (%)", min_value=0.0, value=5.0)
        years = st.number_input("Time (Years)", min_value=0.0, value=2.0)

        if operation == "Compound Interest":
            frequency = st.selectbox("Compounding frequency", [1, 2, 4, 12, 365])

        if st.button("Calculate Interest"):
            if operation == "Simple Interest":
                interest = principal * rate * years / 100
                total = principal + interest
                st.latex(r"SI=\frac{P\times R\times T}{100}")
            else:
                total = principal * (1 + rate/(100*frequency))**(frequency*years)
                interest = total - principal
                st.latex(r"A=P\left(1+\frac{r}{n}\right)^{nt}")

            st.metric("Interest", f"{interest:,.2f}")
            st.metric("Total Amount", f"{total:,.2f}")
            add_history("Finance", operation, total)

    elif operation == "Loan EMI":
        principal = st.number_input("Loan Amount", min_value=0.0, value=500000.0)
        annual_rate = st.number_input("Annual Rate (%)", min_value=0.0, value=8.0)
        months = st.number_input("Duration (Months)", min_value=1, value=60)

        if st.button("Calculate EMI"):
            monthly_rate = annual_rate / 1200

            if monthly_rate == 0:
                emi = principal / months
            else:
                emi = principal * monthly_rate * (1+monthly_rate)**months / (
                    (1+monthly_rate)**months - 1
                )

            st.metric("Monthly EMI", f"{emi:,.2f}")
            st.metric("Total Payment", f"{emi*months:,.2f}")
            st.metric("Total Interest", f"{emi*months-principal:,.2f}")

            add_history("Finance", "Loan EMI", emi)

    elif operation == "Return on Investment":
        investment = st.number_input("Initial Investment", min_value=0.0, value=10000.0)
        final_value = st.number_input("Final Value", min_value=0.0, value=15000.0)

        if st.button("Calculate ROI"):
            if investment == 0:
                st.error("Investment must be greater than zero.")
            else:
                roi = ((final_value-investment)/investment)*100
                st.metric("Return on Investment", f"{roi:.2f}%")
                add_history("Finance", "ROI", roi)

    elif operation == "Future Savings":
        monthly = st.number_input("Monthly Deposit", min_value=0.0, value=5000.0)
        rate = st.number_input("Annual Return (%)", min_value=0.0, value=6.0)
        months = st.number_input("Months", min_value=1, value=24)

        if st.button("Calculate Savings"):
            r = rate / 1200

            if r == 0:
                total = monthly * months
            else:
                total = monthly * (((1+r)**months - 1)/r)

            st.metric("Future Savings", f"{total:,.2f}")
            st.metric("Total Deposits", f"{monthly*months:,.2f}")
            st.metric("Estimated Growth", f"{total-monthly*months:,.2f}")

            add_history("Finance", "Future Savings", total)

# =========================================================
# HISTORY
# =========================================================

elif page == "📜 History":

    st.markdown("## 📜 Calculation History")

    st.metric("Total Calculations", st.session_state.total_calculations)

    if st.session_state.history:

        df_history = pd.DataFrame(st.session_state.history)

        st.dataframe(
            df_history,
            use_container_width=True,
            hide_index=True
        )

        csv = df_history.to_csv(index=False).encode("utf-8")

        st.download_button(
            "📥 Download History CSV",
            csv,
            "calculator_history.csv",
            "text/csv"
        )

        if st.button("🗑️ Clear History"):
            st.session_state.history = []
            st.session_state.total_calculations = 0
            st.rerun()

    else:
        st.info("No calculations have been recorded yet.")

# =========================================================
# ABOUT
# =========================================================

elif page == "ℹ️ About":

    st.markdown("""
    <div class="hero">
        <div class="section-label">ABOUT THE APPLICATION</div>
        <h1>Calculator AI</h1>
        <p>Intelligent Mathematical Assistant</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Our Purpose")

    st.write("""
    Calculator AI is a mathematical productivity platform designed
    to help students, educators and professionals solve mathematical
    problems, explore formulas and visualize functions.
    """)

    st.markdown("### Technology Stack")

    technologies = pd.DataFrame({
        "Technology": [
            "Streamlit",
            "SymPy",
            "NumPy",
            "Pandas",
            "Plotly",
            "SciPy"
        ],
        "Purpose": [
            "Interactive web application",
            "Symbolic mathematics",
            "Numerical computing",
            "Data analysis",
            "Interactive visualizations",
            "Statistical analysis"
        ]
    })

    st.dataframe(technologies, use_container_width=True, hide_index=True)

    st.markdown("### Application Modules")
    st.write("""
    - Mathematical expression evaluation
    - Algebra and equation solving
    - Statistical analysis
    - Matrix operations
    - Interactive function graphing
    - Geometry calculations
    - Financial calculations
    - Session-based calculation history
    """)

    st.success("Calculator AI is ready to assist with your mathematical calculations.")

# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown("""
<div style="text-align:center; padding:15px;">
    <p style="color:#a6b2ca;">
        🧮 <b>Calculator AI</b> | Intelligent Mathematical Assistant
    </p>
    <p style="color:#71809e; font-size:12px;">
        Built with Python, Streamlit, SymPy, NumPy and Plotly
    </p>
</div>
""", unsafe_allow_html=True)
