"""
Calculator AI — a Streamlit app
--------------------------------
Features
  1. Smart Calculator : button keypad + typed expressions (sin, cos, log, sqrt, ^, %, π, e)
  2. AI Math Assistant: ask in plain English, e.g.
        "solve x^2 - 5x + 6 = 0"
        "derivative of sin(x)*x^2"
        "integrate x^2 from 0 to 3"
        "limit of sin(x)/x as x -> 0"
        "simplify (x^2-1)/(x-1)"
        "factor x^3 - 8"   "expand (x+2)^3"
        "what is 15% of 240"   "square root of 144"
  3. Graph Plotter    : plot up to 3 functions of x
  4. History          : every result is saved and can be downloaded as CSV

Run:
    pip install -r requirements.txt
    streamlit run app.py
"""

import re
from datetime import datetime

import numpy as np
import pandas as pd
# Plotly is the preferred interactive chart engine. Keep a native Streamlit
# fallback so the calculator still starts if an environment misses Plotly.
try:
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    go = None
    PLOTLY_AVAILABLE = False
import streamlit as st
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)

# ------------------------------------------------------------------
# Page setup & styling
# ------------------------------------------------------------------
st.set_page_config(page_title="Calculator AI", page_icon="🧮", layout="wide")

st.markdown(
    """
    <style>
    .main-title {font-size: 2.6rem; font-weight: 800; margin-bottom: 0;
                 background: linear-gradient(90deg,#6366f1,#06b6d4);
                 -webkit-background-clip: text; -webkit-text-fill-color: transparent;}
    .subtitle {color: #6b7280; margin-top: 0;}
    .display {background:#0f172a; color:#e2e8f0; border-radius:14px;
              padding:18px 20px; font-family: 'Courier New', monospace;
              text-align:right; min-height:96px; margin-bottom:12px;}
    .display .expr {font-size:1.1rem; color:#94a3b8; word-wrap:break-word;}
    .display .res  {font-size:2.2rem; font-weight:700; color:#f8fafc; word-wrap:break-word;}
    .answer-box {background:linear-gradient(135deg,#eef2ff,#ecfeff); border-left:6px solid #6366f1;
                 border-radius:10px; padding:16px 20px; margin:10px 0; color:#111827;}
    div.stButton > button {width:100%; height:3.1rem; font-size:1.2rem; font-weight:600;
                           border-radius:10px;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# Session state
# ------------------------------------------------------------------
defaults = {"expr": "", "result": "", "history": [], "angle_mode": "Radians"}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

x, y, z, t = sp.symbols("x y z t")
TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)


def add_history(kind: str, question: str, answer: str) -> None:
    st.session_state.history.insert(
        0,
        {
            "Time": datetime.now().strftime("%H:%M:%S"),
            "Type": kind,
            "Input": question,
            "Result": answer,
        },
    )


# ------------------------------------------------------------------
# Expression parsing helpers
# ------------------------------------------------------------------
def clean_text(text: str) -> str:
    """Convert friendly symbols into SymPy-readable text."""
    text = text.strip().rstrip("?").strip()
    replacements = {
        "×": "*", "÷": "/", "−": "-", "π": "pi", "√": "sqrt",
        "²": "^2", "³": "^3", "ln(": "log(",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    # sqrt9 / sqrt 9 -> sqrt(9)
    text = re.sub(r"sqrt\s*(\d+(?:\.\d+)?)", r"sqrt(\1)", text)
    # 50% -> (50/100)
    text = re.sub(r"(\d+(?:\.\d+)?)\s*%", r"(\1/100)", text)
    # log10(...) -> log(..., 10)
    text = re.sub(r"log10\(([^()]*)\)", r"log(\1, 10)", text)
    return text


def local_namespace(angle_mode: str = "Radians") -> dict:
    ns = {
        "x": x, "y": y, "z": z, "t": t,
        "pi": sp.pi, "e": sp.E, "E": sp.E,
        "sqrt": sp.sqrt, "log": sp.log, "exp": sp.exp, "abs": sp.Abs,
        "factorial": sp.factorial,
        "asin": sp.asin, "acos": sp.acos, "atan": sp.atan,
        "sinh": sp.sinh, "cosh": sp.cosh, "tanh": sp.tanh,
    }
    if angle_mode == "Degrees":
        ns["sin"] = lambda a: sp.sin(a * sp.pi / 180)
        ns["cos"] = lambda a: sp.cos(a * sp.pi / 180)
        ns["tan"] = lambda a: sp.tan(a * sp.pi / 180)
    else:
        ns["sin"], ns["cos"], ns["tan"] = sp.sin, sp.cos, sp.tan
    return ns


def to_sympy(text: str, angle_mode: str = "Radians", evaluate: bool = True):
    return parse_expr(clean_text(text), local_dict=local_namespace(angle_mode),
                      transformations=TRANSFORMS, evaluate=evaluate)


def pretty_number(value) -> str:
    """Show integers cleanly and decimals to 10 significant digits."""
    try:
        if value.has(sp.zoo) or value.has(sp.nan):
            return "Undefined"
        if value == sp.oo:
            return "∞"
        if value == -sp.oo:
            return "-∞"
        if value.is_Integer:
            return str(value)
        if value.is_number and value.is_real:
            num = float(value)
            if num.is_integer() and abs(num) < 1e15:
                return str(int(num))
            return f"{num:.10g}"
        if value.is_number:
            return str(sp.N(value, 10))
    except Exception:
        pass
    return str(value)


def evaluate_calc(text: str, angle_mode: str) -> str:
    expr = to_sympy(text, angle_mode)
    if expr.free_symbols:
        return str(sp.simplify(expr))
    return pretty_number(sp.N(expr, 15))


# ------------------------------------------------------------------
# AI Math Assistant (natural-language understanding with SymPy)
# ------------------------------------------------------------------
def pick_variable(expr) -> sp.Symbol:
    syms = sorted(expr.free_symbols, key=lambda s: s.name)
    if x in syms or not syms:
        return x
    return syms[0]


def split_variable(text: str):
    """Remove 'with respect to x' / trailing 'dx' and return (clean_text, symbol or None)."""
    text = text.strip()
    var = None
    m = re.search(r"\s*(?:with\s+respect\s+to|wrt|w\.r\.t\.?)\s*([a-z])\s*$", text)
    if m:
        var = sp.Symbol(m.group(1))
        text = text[:m.start()].strip()
    m = re.search(r"\s+d([a-z])\s*$", text)
    if m:
        var = var or sp.Symbol(m.group(1))
        text = text[:m.start()].strip()
    return text, var


def latex(e) -> str:
    return sp.latex(e)


def ai_solve(question: str):
    """
    Returns (intent, steps) where steps is a list of
    ("text", str) or ("latex", str) items to render.
    """
    q = question.strip()
    ql = q.lower().rstrip("?").strip()
    steps = []

    # ---- 1. Percentage: "what is 15% of 240" / "15 percent of 240"
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:%|percent)\s*of\s*(\d+(?:\.\d+)?)", ql)
    if m:
        p, n = float(m.group(1)), float(m.group(2))
        ans = p / 100 * n
        steps += [("text", f"Percentage means 'out of 100', so {p:g}% = {p:g}/100."),
                  ("latex", rf"\frac{{{p:g}}}{{100}} \times {n:g} = {ans:g}")]
        return "Percentage", steps, f"{ans:g}"

    # ---- 2. Square / cube root in words
    m = re.search(r"(square|cube)\s+root\s+of\s+(.+)", ql)
    if m:
        kind, inner = m.group(1), to_sympy(m.group(2))
        res = sp.sqrt(inner) if kind == "square" else sp.root(inner, 3)
        res = sp.nsimplify(res)
        root_sym = r"\sqrt" if kind == "square" else r"\sqrt[3]"
        steps += [("text", f"Taking the {kind} root:"),
                  ("latex", rf"{root_sym}{{{latex(inner)}}} = {latex(res)}")]
        return f"{kind.title()} root", steps, pretty_number(sp.N(res)) if res.is_number else str(res)

    # ---- 3. Derivative
    m = re.search(r"(?:derivative|differentiate|d/dx)\s*(?:of)?\s*(.+)", ql)
    if m:
        body_txt, var = split_variable(m.group(1))
        expr = to_sympy(body_txt)
        var = var or pick_variable(expr)
        d = sp.diff(expr, var)
        ds = sp.simplify(d)
        steps += [("text", f"Differentiate with respect to {var}:"),
                  ("latex", rf"\frac{{d}}{{d{var}}}\left({latex(expr)}\right) = {latex(d)}")]
        if ds != d:
            steps += [("text", "Simplified:"), ("latex", latex(ds))]
        return "Derivative", steps, str(ds)

    # ---- 4. Definite / indefinite integral
    m = re.search(r"(?:integrate|integral\s+of|integral)\s+(.+?)\s+from\s+(.+?)\s+to\s+(.+)", ql)
    if m:
        body_txt, var = split_variable(m.group(1))
        expr = to_sympy(body_txt)
        upper_txt, var2 = split_variable(m.group(3))
        a, b = to_sympy(m.group(2)), to_sympy(upper_txt)
        var = var or var2 or pick_variable(expr)
        anti = sp.integrate(expr, var)
        val = sp.simplify(sp.integrate(expr, (var, a, b)))
        steps += [("text", "Find the antiderivative first:"),
                  ("latex", rf"\int {latex(expr)}\,d{var} = {latex(anti)}"),
                  ("text", "Apply the limits (upper − lower):"),
                  ("latex", rf"\int_{{{latex(a)}}}^{{{latex(b)}}} {latex(expr)}\,d{var} = {latex(val)}")]
        ans = pretty_number(sp.N(val)) if val.is_number else str(val)
        return "Definite integral", steps, ans
    m = re.search(r"(?:integrate|integral\s+of|integral|antiderivative\s+of)\s+(.+)", ql)
    if m:
        body_txt, var = split_variable(m.group(1))
        expr = to_sympy(body_txt)
        var = var or pick_variable(expr)
        anti = sp.integrate(expr, var)
        steps += [("text", f"Integrate with respect to {var}:"),
                  ("latex", rf"\int {latex(expr)}\,d{var} = {latex(anti)} + C")]
        return "Indefinite integral", steps, f"{anti} + C"

    # ---- 5. Limit: "limit of sin(x)/x as x -> 0"
    m = re.search(r"limit\s*(?:of)?\s*(.+?)\s+as\s+(\w+)\s*(?:->|→|approaches|tends to)\s*(.+)", ql)
    if m:
        expr = to_sympy(m.group(1))
        var = sp.Symbol(m.group(2))
        point_txt = m.group(3).replace("infinity", "oo").replace("inf", "oo")
        point = to_sympy(point_txt)
        expr = expr.subs(x, var) if var != x else expr
        res = sp.limit(expr, var, point)
        steps += [("text", "Evaluate the limit:"),
                  ("latex", rf"\lim_{{{var} \to {latex(point)}}} {latex(expr)} = {latex(res)}")]
        return "Limit", steps, str(res)

    # ---- 6. Simplify / factor / expand
    for word, func, label in [("simplify", sp.simplify, "Simplify"),
                              ("factorise", sp.factor, "Factor"),
                              ("factorize", sp.factor, "Factor"),
                              ("factor", sp.factor, "Factor"),
                              ("expand", sp.expand, "Expand")]:
        if re.match(rf"{word}\b", ql):
            expr = to_sympy(ql[len(word):].strip().lstrip(":").strip())
            res = func(expr)
            steps += [("text", f"{label} the expression:"),
                      ("latex", rf"{latex(expr)} = {latex(res)}")]
            return label, steps, str(res)

    # ---- 7. Solve equations (single or system separated by "and" / ",")
    body = re.sub(r"^(solve|find\s+x|find|roots?\s+of)\s*(for\s+\w+)?\s*:?", "", ql).strip()
    if "=" in body or ql.startswith("solve") or ql.startswith("roots"):
        parts = [p for p in re.split(r"\s+and\s+|,|;", body) if p.strip()]
        equations = []
        for part in parts:
            if "=" in part:
                lhs, rhs = part.split("=", 1)
                equations.append(sp.Eq(to_sympy(lhs), to_sympy(rhs)))
            else:
                equations.append(sp.Eq(to_sympy(part), 0))
        symbols = sorted(set().union(*[eq.free_symbols for eq in equations]), key=lambda s: s.name)
        if not symbols:
            raise ValueError("No variable found to solve for.")
        if len(equations) == 1:
            eq = equations[0]
            var = pick_variable(eq)
            steps.append(("text", "Write the equation:"))
            steps.append(("latex", latex(eq)))
            poly_expr = sp.simplify(eq.lhs - eq.rhs)
            try:
                poly = sp.Poly(poly_expr, var)
                if poly.degree() == 2:
                    a, b, c = poly.all_coeffs()
                    disc = sp.simplify(b**2 - 4*a*c)
                    steps += [("text", "It is a quadratic, so use the quadratic formula:"),
                              ("latex", r"x = \frac{-b \pm \sqrt{b^2-4ac}}{2a}"),
                              ("latex", rf"a={latex(a)},\; b={latex(b)},\; c={latex(c)},\; "
                                        rf"\Delta = b^2-4ac = {latex(disc)}")]
            except Exception:
                pass
            sols = sp.solve(eq, var)
            steps.append(("text", f"Solve for {var}:"))
            steps.append(("latex", ", ".join(f"{var} = {latex(s)}" for s in sols) or r"\text{No solution}"))
            ans = ", ".join(f"{var} = {pretty_number(sp.N(s)) if s.is_number else s}" for s in sols)
            return "Equation", steps, ans or "No solution"
        sols = sp.solve(equations, symbols, dict=True)
        steps.append(("text", "Solve the system of equations:"))
        steps.append(("latex", r"\begin{cases}" + r"\\".join(latex(e) for e in equations) + r"\end{cases}"))
        if not sols:
            return "System of equations", steps, "No solution"
        for s in sols:
            steps.append(("latex", ",\\; ".join(f"{latex(k)} = {latex(v)}" for k, v in s.items())))
        ans = "; ".join(", ".join(f"{k} = {v}" for k, v in s.items()) for s in sols)
        return "System of equations", steps, ans

    # ---- 8. Fallback: plain arithmetic / expression
    text = re.sub(r"^(what\s+is|calculate|compute|evaluate|find)\s+", "", ql)
    text = (text.replace(" plus ", "+").replace(" minus ", "-")
                .replace(" times ", "*").replace(" multiplied by ", "*")
                .replace(" divided by ", "/").replace(" over ", "/")
                .replace(" to the power of ", "^").replace(" squared", "^2")
                .replace(" cubed", "^3"))
    expr = to_sympy(text)
    if expr.free_symbols:
        res = sp.simplify(expr)
        steps += [("text", "Simplify the expression:"), ("latex", rf"{latex(expr)} = {latex(res)}")]
        return "Expression", steps, str(res)
    val = sp.N(expr, 15)
    try:
        shown = latex(to_sympy(text, evaluate=False))
    except Exception:
        shown = latex(expr)
    steps += [("text", "Evaluate:"), ("latex", rf"{shown} = {pretty_number(val)}")]
    return "Arithmetic", steps, pretty_number(val)


# ------------------------------------------------------------------
# Header + sidebar
# ------------------------------------------------------------------
st.markdown('<p class="main-title">🧮 Calculator AI</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Calculate, ask math questions in plain English, '
            'and plot graphs — all in one place.</p>', unsafe_allow_html=True)

with st.sidebar:
    st.header("⚙️ Settings")
    st.session_state.angle_mode = st.radio("Angle mode (calculator)", ["Radians", "Degrees"],
                                           index=0 if st.session_state.angle_mode == "Radians" else 1)
    st.divider()
    st.subheader("💡 Try asking the AI")
    st.markdown(
        "- `solve x^2 - 5x + 6 = 0`\n"
        "- `solve 2x + y = 7 and x - y = 2`\n"
        "- `derivative of x^3 * sin(x)`\n"
        "- `integrate x^2 from 0 to 3`\n"
        "- `limit of sin(x)/x as x -> 0`\n"
        "- `factor x^3 - 8`\n"
        "- `what is 15% of 240`\n"
        "- `square root of 225`"
    )
    st.divider()
    st.caption(f"Calculations this session: **{len(st.session_state.history)}**")

tab_calc, tab_ai, tab_graph, tab_hist = st.tabs(
    ["🔢 Calculator", "🤖 AI Math Assistant", "📈 Graph Plotter", "🕘 History"]
)

# ------------------------------------------------------------------
# Tab 1: Calculator
# ------------------------------------------------------------------
def press(key: str) -> None:
    if key == "C":
        st.session_state.expr, st.session_state.result = "", ""
    elif key == "⌫":
        st.session_state.expr = st.session_state.expr[:-1]
    elif key == "=":
        expr_text = st.session_state.expr
        if not expr_text:
            return
        try:
            res = evaluate_calc(expr_text, st.session_state.angle_mode)
            st.session_state.result = res
            add_history("Calculator", expr_text, res)
        except Exception:
            st.session_state.result = "Error"
    elif key == "Ans":
        if st.session_state.result not in ("", "Error"):
            st.session_state.expr += st.session_state.result
    else:
        st.session_state.expr += key


with tab_calc:
    left, right = st.columns([3, 2], gap="large")
    with left:
        shown_expr = st.session_state.expr or "0"
        shown_res = st.session_state.result
        st.markdown(
            f'<div class="display"><div class="expr">{shown_expr}</div>'
            f'<div class="res">{shown_res}</div></div>',
            unsafe_allow_html=True,
        )
        keypad = [
            ["sin(", "cos(", "tan(", "log(", "√("],
            ["(", ")", "^", "π", "e"],
            ["7", "8", "9", "÷", "C"],
            ["4", "5", "6", "×", "⌫"],
            ["1", "2", "3", "-", "%"],
            ["0", ".", "Ans", "+", "="],
        ]
        for r, row in enumerate(keypad):
            cols = st.columns(5)
            for c, key in enumerate(row):
                btn_type = "primary" if key == "=" else "secondary"
                cols[c].button(key, key=f"k_{r}_{c}", on_click=press, args=(key,), type=btn_type)

    with right:
        st.subheader("⌨️ Type an expression")
        typed = st.text_input("Expression", placeholder="e.g. 2^10 + sqrt(81) * sin(pi/6)",
                              label_visibility="collapsed")
        if st.button("Calculate", type="primary", key="typed_calc"):
            if typed.strip():
                try:
                    res = evaluate_calc(typed, st.session_state.angle_mode)
                    st.success(f"**{typed} = {res}**")
                    add_history("Calculator", typed, res)
                except Exception as err:
                    st.error(f"Could not calculate that: {err}")
        st.info(f"Angle mode: **{st.session_state.angle_mode}** (change it in the sidebar).\n\n"
                "Supported: `+ - * / ^ %`, `sqrt`, `log` (natural), `log10`, `exp`, `sin/cos/tan`, "
                "`asin/acos/atan`, `factorial`, `abs`, `pi`, `e`.")

# ------------------------------------------------------------------
# Tab 2: AI Math Assistant
# ------------------------------------------------------------------
with tab_ai:
    st.subheader("Ask any math question in plain English")
    question = st.text_area("Your question", height=90,
                            placeholder="e.g. solve x^2 - 5x + 6 = 0   or   integrate x^2 from 0 to 3")
    show_steps = st.toggle("Show step-by-step working", value=True)
    if st.button("✨ Solve with AI", type="primary"):
        if not question.strip():
            st.warning("Please type a question first.")
        else:
            with st.spinner("Thinking..."):
                try:
                    intent, steps, answer = ai_solve(question)
                    answer = answer.replace("**", "^")
                    st.markdown(
                        f'<div class="answer-box"><b>Detected task:</b> {intent}<br>'
                        f'<span style="font-size:1.4rem;"><b>Answer:</b> {answer}</span></div>',
                        unsafe_allow_html=True,
                    )
                    if show_steps:
                        with st.expander("📝 Step-by-step solution", expanded=True):
                            for n, (kind, content) in enumerate(steps, start=1):
                                if kind == "text":
                                    st.markdown(f"**Step {n}.** {content}")
                                else:
                                    st.latex(content)
                    add_history(f"AI · {intent}", question, answer)
                except Exception as err:
                    st.error("Sorry, I couldn't understand that question. "
                             "Try rephrasing it like the examples in the sidebar.")
                    st.caption(f"Details: {err}")

# ------------------------------------------------------------------
# Tab 3: Graph Plotter
# ------------------------------------------------------------------
with tab_graph:
    st.subheader("Plot functions of x")
    c1, c2, c3 = st.columns(3)
    f1 = c1.text_input("f(x)", "sin(x)")
    f2 = c2.text_input("g(x) (optional)", "x^2/10")
    f3 = c3.text_input("h(x) (optional)", "")
    r1, r2, r3 = st.columns(3)
    x_min = r1.number_input("x min", value=-10.0)
    x_max = r2.number_input("x max", value=10.0)
    points = r3.slider("Resolution (points)", 100, 2000, 600, step=100)

    if x_min >= x_max:
        st.error("x min must be smaller than x max.")
    else:
        xs = np.linspace(x_min, x_max, points)
        fig = go.Figure() if PLOTLY_AVAILABLE else None
        chart_data = {}
        colors = ["#6366f1", "#06b6d4", "#f59e0b"]
        roots = []
        for label, func_text, color in zip(["f(x)", "g(x)", "h(x)"], [f1, f2, f3], colors):
            if not func_text.strip():
                continue
            try:
                expr = to_sympy(func_text)
                f = sp.lambdify(x, expr, modules=["numpy"])
                with np.errstate(all="ignore"):
                    raw = np.asarray(f(xs), dtype=complex) * np.ones_like(xs)
                    ys = np.where(np.abs(raw.imag) > 1e-9, np.nan, raw.real).astype(float)
                ys[np.abs(ys) > 1e6] = np.nan   # break the line at asymptotes
                if PLOTLY_AVAILABLE:
                    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", name=f"{label} = {func_text}",
                                             line=dict(color=color, width=3)))
                else:
                    chart_data[f"{label} = {func_text}"] = ys
                # Find real roots in range for f(x) only
                if label == "f(x)":
                    finite = ys[np.isfinite(ys)]
                    y_range = float(finite.max() - finite.min()) if finite.size else 0.0
                    for i in range(len(xs) - 1):
                        y0, y1 = ys[i], ys[i + 1]
                        if np.isfinite(y0) and np.isfinite(y1) and abs(y1 - y0) < 0.25 * y_range + 1e-12:
                            if y0 == 0:
                                roots.append(round(float(xs[i]), 3))
                            elif y0 * y1 < 0:
                                # linear interpolation for a better estimate
                                roots.append(round(float(xs[i] - y0 * (xs[i + 1] - xs[i]) / (y1 - y0)), 3))
                    roots = roots[:10]
            except Exception as err:
                st.warning(f"Could not plot {label}: {err}")
        if PLOTLY_AVAILABLE:
            fig.add_hline(y=0, line_color="gray", line_width=1)
            fig.add_vline(x=0, line_color="gray", line_width=1)
            fig.update_layout(height=520, template="plotly_white", hovermode="x unified",
                              xaxis_title="x", yaxis_title="y",
                              legend=dict(orientation="h", y=1.08))
            st.plotly_chart(fig, use_container_width=True)
        elif chart_data:
            st.info("Interactive Plotly charts are unavailable in this environment; showing a native Streamlit chart instead.")
            fallback_df = pd.DataFrame(chart_data, index=xs)
            fallback_df.index.name = "x"
            st.line_chart(fallback_df, use_container_width=True)
        else:
            st.warning("Enter at least one valid function to display a graph.")
        if roots:
            st.caption(f"Approximate x-intercepts of f(x) in this range: {roots}")

# ------------------------------------------------------------------
# Tab 4: History
# ------------------------------------------------------------------
with tab_hist:
    st.subheader("Calculation history")
    if st.session_state.history:
        df = pd.DataFrame(st.session_state.history)
        st.dataframe(df, hide_index=True)
        h1, h2 = st.columns(2)
        h1.download_button("⬇️ Download as CSV", df.to_csv(index=False).encode("utf-8"),
                           file_name="calculator_ai_history.csv", mime="text/csv")
        if h2.button("🗑️ Clear history"):
            st.session_state.history = []
            st.rerun()
    else:
        st.info("No calculations yet. Results from the calculator and AI assistant will appear here.")

st.divider()
st.caption("Calculator AI · Built with Streamlit, SymPy, NumPy and Plotly")
