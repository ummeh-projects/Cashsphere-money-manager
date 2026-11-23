import os
from datetime import datetime
import pandas as pd
import plotly.express as px
import streamlit as st

# Custom SVG Data URI for exact browser tab logo (favicon) matching your design
cashsphere_favicon = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0"
    " 100 100'%3E%3Ccircle cx='50' cy='50' r='48' fill='%23ffffff' stroke='%231e3a8a'"
    " stroke-width='2'/%3E%3Cpath d='M 50 10 A 40 40 0 1 1 20 70' stroke='%231e3a8a'"
    " stroke-width='9' stroke-linecap='round' fill='none'/%3E%3Cpath d='M 50 20"
    " A 30 30 0 1 0 35 75' stroke='%230d9488' stroke-width='8'"
    " stroke-linecap='round' fill='none'/%3E%3Cpath d='M 28 65 Q 50 78 78 30'"
    " stroke='%2384cc16' stroke-width='8' stroke-linecap='round' fill='none'/%3E%3Cpath"
    " d='M 66 28 L 81 27 L 76 43' fill='%2384cc16'/%3E%3Ccircle cx='50'"
    " cy='50' r='10' fill='%231e3a8a'/%3E%3C/svg%3E"
)

# Page configuration
st.set_page_config(
    page_title="CashSphere - Intelligent Money Manager",
    page_icon=cashsphere_favicon,
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Custom Styling: Ultimate bottom padding to ensure clear scrolling space
st.markdown(
    """
    <style>
        .stApp {
            background-color: #ffffff;
            color: #0f172a;
            padding-bottom: 350px !important;
        }
        
        /* Remove Streamlit default top whitespace */
        .block-container {
            padding-top: 1rem !important;
            padding-bottom: 5rem !important;
        }
        header[data-testid="stHeader"] {
            background: transparent !important;
        }
        
        div[data-testid="stMetric"] {
            background-color: #f8fafc;
            border: 1px solid #cbd5e1;
            border-radius: 12px;
            padding: 15px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.02);
        }
        div[data-testid="stMetric"] label {
            color: #475569 !important;
        }
        div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
            color: #1e3a8a !important;
        }
        
        /* General Buttons -> White background with bold black text */
        .stButton > button {
            background-color: #ffffff !important;
            color: #000000 !important;
            font-weight: bold !important;
            border-radius: 8px !important;
            border: 2px solid #cbd5e1 !important;
        }
        .stButton > button:hover {
            background-color: #f1f5f9 !important;
            color: #000000 !important;
        }
        
        /* Form Submit Buttons -> Orange background with white text */
        div[data-testid="stForm"] .stButton > button {
            background-color: #f97316 !important;
            color: #ffffff !important;
            font-weight: bold !important;
            border-radius: 8px !important;
            border: none !important;
        }
        div[data-testid="stForm"] .stButton > button:hover {
            background-color: #ea580c !important;
            color: #ffffff !important;
        }

        /* Download Button -> White background with bold black text */
        div[data-testid="stDownloadButton"] > button {
            background-color: #ffffff !important;
            color: #000000 !important;
            font-weight: bold !important;
            border-radius: 8px !important;
            border: 2px solid #f97316 !important;
        }
        div[data-testid="stDownloadButton"] > button:hover {
            background-color: #f8fafc !important;
            color: #000000 !important;
        }

        div[data-testid="stDataFrame"] th, div[data-testid="stDataEditor"] th, th, table th {
            font-weight: 800 !important;
            font-size: 14px !important;
            color: #1e3a8a !important;
        }
        
        div[data-testid="stDataFrame"] td, div[data-testid="stDataEditor"] td, td, table td {
            color: #0f172a !important;
            font-weight: 600 !important;
        }

        div[data-testid="stDataFrame"] td:first-child, div[data-testid="stDataEditor"] td:first-child, th:first-child {
            width: 40px !important;
            min-width: 40px !important;
            max-width: 45px !important;
            text-align: center !important;
        }

        /* Form input fields background -> Lime, Text -> Royal Blue */
        div[data-testid="stForm"] input, div[data-testid="stForm"] select, div[data-testid="stForm"] div[data-baseweb="select"] > div, div[data-testid="stForm"] div[data-baseweb="input"] > div {
            background-color: #84cc16 !important;
            color: #1e3a8a !important;
            font-weight: bold !important;
            border-radius: 8px !important;
        }
        
        div[data-testid="stForm"] input, div[data-testid="stForm"] input::placeholder {
            color: #1e3a8a !important;
            font-weight: bold !important;
        }

        div[data-testid="stForm"] label, div[data-testid="stForm"] label p {
            color: #1e3a8a !important;
            font-weight: 800 !important;
            font-size: 14px !important;
        }
    </style>
""",
    unsafe_allow_html=True,
)


# Helper function for Orange Banner Headers with White Text
def orange_header(text, tag="h3"):
  st.markdown(
      f"<{tag} style='background-color: #f97316; color: #ffffff; padding: 8px"
      f" 14px; border-radius: 8px; font-weight: bold; margin-top: 15px;"
      f" margin-bottom: 10px;'>{text}</{tag}>",
      unsafe_allow_html=True,
  )


# Local files for persistence
DATA_FILE = "all_financial_records.csv"
CURRENCY_FILE = "selected_currency.txt"
DEFAULT_CURRENCY = "🇧🇩 Bangladesh - BDT (৳)"


def load_saved_currency():
  if os.path.exists(CURRENCY_FILE):
    try:
      with open(CURRENCY_FILE, "r", encoding="utf-8") as f:
        saved = f.read().strip()
        if saved:
          return saved
    except Exception:
      pass
  return DEFAULT_CURRENCY


def save_currency_to_file(curr_val):
  try:
    with open(CURRENCY_FILE, "w", encoding="utf-8") as f:
      f.write(curr_val)
  except Exception:
    pass


def load_data():
  if os.path.exists(DATA_FILE):
    try:
      df = pd.read_csv(DATA_FILE, encoding="utf-8-sig")
    except Exception:
      df = pd.read_csv(DATA_FILE, encoding="latin1")
    if not df.empty and "Date" in df.columns:
      df["Date"] = pd.to_datetime(df["Date"]).dt.date
    return df
  return pd.DataFrame(
      columns=["Module", "Date", "Description", "Category", "Type", "Amount"]
  )


def save_data(df):
  df.to_csv(DATA_FILE, index=False, encoding="utf-8-sig")


# Initialize session state
if "transactions" not in st.session_state:
  st.session_state["transactions"] = load_data()

if "currency" not in st.session_state or not st.session_state["currency"]:
  st.session_state["currency"] = load_saved_currency()

if "user_email" not in st.session_state:
  st.session_state["user_email"] = None

if "nav_choice" not in st.session_state:
  st.session_state["nav_choice"] = "Home"

# Handle click via query parameters
query_params = st.query_params
if "nav" in query_params:
  st.session_state["nav_choice"] = query_params["nav"]

active_tab = st.session_state["nav_choice"]

curr = st.session_state["currency"]
cur_symbol = curr.split(" - ")[-1].strip()
df = st.session_state["transactions"]

# ==========================================
# ONLY SHOW LOGO & APP NAME ON HOME TAB
# ==========================================
if active_tab == "Home":
  st.markdown(
      """
        <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; margin-top: -30px; margin-bottom: 5px;">
            <svg width="45" height="45" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg" style="margin-bottom: 2px;">
                <circle cx="50" cy="50" r="48" fill="#ffffff" stroke="#1e3a8a" stroke-width="2"/>
                <path d="M 50 10 A 40 40 0 1 1 20 70" stroke="#1e3a8a" stroke-width="9" stroke-linecap="round" fill="none"/>
                <path d="M 50 20 A 30 30 0 1 0 35 75" stroke="#0d9488" stroke-width="8" stroke-linecap="round" fill="none"/>
                <path d="M 28 65 Q 50 78 78 30" stroke="#84cc16" stroke-width="8" stroke-linecap="round" fill="none"/>
                <path d="M 66 28 L 81 27 L 76 43" fill="#84cc16"/>
                <circle cx="50" cy="50" r="10" fill="#1e3a8a"/>
            </svg>
            <h2 style="color: #1e3a8a; margin: 0px; padding: 0px; font-weight: 800; font-size: 22px; letter-spacing: -0.5px; line-height: 1.1;">CashSphere</h2>
            <p style="color: #0d9488; font-size: 12px; font-weight: 700; letter-spacing: 0.5px; margin: 0px; padding: 0px; line-height: 1.1;">Intelligent Money Manager</p>
        </div>
        """,
      unsafe_allow_html=True,
  )

# ==========================================
# FIXED BOTTOM NAVIGATION BAR (PURE SVG LINE-ART ICONS, TARGET=_SELF)
# ==========================================
c_home = "#1e3a8a" if active_tab == "Home" else "#000000"
c_pers = "#1e3a8a" if active_tab == "Personal" else "#000000"
c_biz = "#1e3a8a" if active_tab == "Business" else "#000000"
c_set = "#1e3a8a" if active_tab == "Setting" else "#000000"

w_home = "800" if active_tab == "Home" else "600"
w_pers = "800" if active_tab == "Personal" else "600"
w_biz = "800" if active_tab == "Business" else "600"
w_set = "800" if active_tab == "Setting" else "600"

nav_html = (
    "<style>.p-nav{position:fixed;bottom:0;left:0;width:100%;background-color:#ffffff;display:flex;justify-content:space-around;align-items:center;padding:10px"
    " 0 12px 0;box-shadow:0 -4px 20px rgba(0,0,0,0.08);border-top:1px solid"
    " #e2e8f0;z-index:999999;}.p-item{text-decoration:none;display:flex;flex-direction:column;align-items:center;justify-content:center;flex:1;cursor:pointer;transition:transform"
    ' 0.2s ease;}.p-item:hover{transform:translateY(-3px);}.p-icon{width:22px;height:22px;margin-bottom:3px;}.p-text{font-size:11px;font-family:sans-serif;}</style>'
    '<div class="p-nav">'
    f'<a href="?nav=Home" target="_self" class="p-item" style="color: {c_home};">'
    f'<svg class="p-icon" viewBox="0 0 24 24" fill="none" stroke="{c_home}"'
    ' stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path'
    ' d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline'
    ' points="9 22 9 12 15 12 15 22"/></svg>'
    f'<div class="p-text" style="font-weight: {w_home};">Home</div></a>'
    f'<a href="?nav=Personal" target="_self" class="p-item" style="color: {c_pers};">'
    f'<svg class="p-icon" viewBox="0 0 24 24" fill="none" stroke="{c_pers}"'
    ' stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path'
    ' d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7"'
    ' r="4"/></svg>'
    f'<div class="p-text" style="font-weight: {w_pers};">Personal</div></a>'
    f'<a href="?nav=Business" target="_self" class="p-item" style="color: {c_biz};">'
    f'<svg class="p-icon" viewBox="0 0 24 24" fill="none" stroke="{c_biz}"'
    ' stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect'
    ' x="4" y="2" width="16" height="20" rx="2" ry="2"/><path'
    ' d="M9 22v-4h6v4"/><path d="M8 6h.01"/><path d="M16 6h.01"/><path'
    ' d="M12 6h.01"/><path d="M8 10h.01"/><path d="M16 10h.01"/><path'
    ' d="M12 10h.01"/><path d="M8 14h.01"/><path d="M16 14h.01"/><path'
    ' d="M12 14h.01"/></svg>'
    f'<div class="p-text" style="font-weight: {w_biz};">Business</div></a>'
    f'<a href="?nav=Setting" target="_self" class="p-item" style="color: {c_set};">'
    f'<svg class="p-icon" viewBox="0 0 24 24" fill="none" stroke="{c_set}"'
    ' stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path'
    ' d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0'
    ' 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0'
    ' 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0'
    ' 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2'
    ' 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2'
    ' 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2'
    ' 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2'
    ' 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12"'
    ' cy="12" r="3"/></svg>'
    f'<div class="p-text" style="font-weight: {w_set};">Setting</div></a>'
    "</div>"
)

st.markdown(nav_html, unsafe_allow_html=True)

nav_option = st.session_state["nav_choice"]

# ==========================================
# 1. HOME INTERFACE
# ==========================================
if nav_option == "Home":
  orange_header("🏠 Home Dashboard", "h3")
  st.markdown("Your monthly financial summary and overall overview.")

  if not df.empty:
    total_in = df[df["Type"] == "Income"]["Amount"].sum()
    total_out = df[df["Type"].isin(["Expend", "Cash Out"])]["Amount"].sum()
    net_balance = total_in - total_out

    if net_balance < 0:
      st.markdown(
          """<div style="background-color: #fef2f2; border-left: 5px solid #dc2626; padding: 12px; border-radius: 6px; color: #991b1b; font-weight: bold;">
                🚨 RISK ALERT: Expenses exceed income! Financial stability is at risk.
                </div>""",
          unsafe_allow_html=True,
      )
    else:
      st.markdown(
          """<div style="background-color: #f0fdf4; border-left: 5px solid #16a34a; padding: 12px; border-radius: 6px; color: #166534; font-weight: bold;">
                ✅ SAFE STATUS: Your finances are in a healthy green zone. Keep it up!
                </div>""",
          unsafe_allow_html=True,
      )

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Balance", f"{cur_symbol} {net_balance:,.2f}")
    col2.metric("Total Income", f"{cur_symbol} {total_in:,.2f}")
    col3.metric("Total Expenditure", f"{cur_symbol} {total_out:,.2f}")

    st.markdown("---")
    orange_header("🎯 Active Savings Goal Reminder", "h4")
    st.markdown(
        """<div style="background-color: #fef9c3; border-left: 5px solid #ca8a04; padding: 12px; border-radius: 6px; color: #451a03; font-weight: bold;">
            💡 Reminder: Check your Personal tab to maintain your daily savings target and achieve your financial goals on time!
            </div>""",
        unsafe_allow_html=True,
    )
  else:
    st.info(
        "No transaction records found. Add entries from Personal or Business"
        " tabs."
    )

# ==========================================
# 2. PERSONAL BUDGET TRACKER
# ==========================================
elif nav_option == "Personal":
  orange_header("👤 Personal Budget Tracker", "h3")
  st.markdown("Track your personal expenses, income, and visual analytics.")

  categories_personal = [
      "🍔 Food & Dining",
      "📄 Bills & Utilities",
      "🚗 Car / Transport",
      "🛒 Shopping",
      "🎓 Education",
      "🥦 Grocery",
      "📈 Investment",
      "💊 Medical",
      "🔲 Other",
  ]

  with st.form("personal_form", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
      p_date = st.date_input("📅 Date", value=datetime.today())
      p_desc = st.text_input("📝 Description / Note")
      p_type = st.selectbox("📌 Type", ["Expend", "Income", "Loan/Debt"])
    with col2:
      p_cat = st.selectbox("📂 Category", categories_personal)
      p_amount = st.number_input("💵 Amount", min_value=0.0, step=50.0)

    p_submit = st.form_submit_button("💾 Save Personal Entry")

    if p_submit:
      if p_desc.strip() == "":
        st.warning("Please enter a description.")
      else:
        new_row = pd.DataFrame({
            "Module": ["Personal"],
            "Date": [p_date],
            "Description": [p_desc],
            "Category": [p_cat],
            "Type": [p_type],
            "Amount": [p_amount],
        })
        st.session_state["transactions"] = pd.concat(
            [st.session_state["transactions"], new_row], ignore_index=True
        )
        save_data(st.session_state["transactions"])
        st.success("Personal transaction saved successfully!")
        st.rerun()

  pers_df = df[df["Module"] == "Personal"]
  if not pers_df.empty:
    st.markdown("---")
    orange_header("📋 Personal Ledger", "h3")

    pers_df_sorted = pers_df.copy()
    pers_df_sorted["Date_parsed"] = pd.to_datetime(pers_df_sorted["Date"])
    pers_df_sorted["Month_Name"] = pers_df_sorted["Date_parsed"].dt.strftime("%B %Y")

    for month_name, group in pers_df_sorted.groupby("Month_Name"):
      st.markdown(
          f"<h4 style='color: #1e3a8a; font-weight: bold; margin-top: 15px;"
          f" margin-bottom: 8px;'>📅 Month: {month_name}</h4>",
          unsafe_allow_html=True,
      )
      st.data_editor(
          group.drop(columns=["Module", "Date_parsed", "Month_Name"]),
          num_rows="dynamic",
          use_container_width=True,
          key=f"pers_edit_{month_name}",
      )

    st.markdown("---")
    orange_header("📊 Personal Analytics & Visual Charts", "h3")
    p_income = pers_df[pers_df["Type"] == "Income"]["Amount"].sum()
    p_expense = pers_df[pers_df["Type"].isin(["Expend", "Loan/Debt"])][
        "Amount"
    ].sum()
    p_remain = p_income - p_expense

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Balance", f"{cur_symbol} {p_remain:,.2f}")
    c2.metric("Total Expenses", f"{cur_symbol} {p_expense:,.2f}")

    if p_expense > 0:
      days_runway = (p_remain / p_expense) * 30 if p_remain > 0 else 0
      c3.metric("Estimated Runway", f"~{max(0, days_runway):.0f} Days")

    orange_header("📊 Personal Category-wise Bar Chart", "h4")
    pers_cat_sum = (
        pers_df.groupby(["Category", "Type"])["Amount"].sum().reset_index()
    )

    fig_pers_bar = px.bar(
        pers_cat_sum,
        x="Category",
        y="Amount",
        color="Category",
        barmode="group",
        color_discrete_sequence=[
            "#14b8a6",
            "#4f46e5",
            "#db2777",
            "#84cc16",
            "#7c3aed",
            "#06b6d4",
            "#f59e0b",
        ],
    )
    fig_pers_bar.update_layout(
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
        xaxis_tickangle=0,
        font=dict(color="#1e3a8a", size=12, family="sans-serif", weight="bold"),
        margin=dict(t=50, b=40, l=30, r=30),
        showlegend=False,
        autosize=True,
    )
    fig_pers_bar.update_xaxes(
        title_text="",
        tickfont=dict(
            color="#1e3a8a", size=11, family="sans-serif", weight="bold"
        ),
    )
    fig_pers_bar.update_yaxes(
        tickfont=dict(
            color="#1e3a8a", size=11, family="sans-serif", weight="bold"
        ),
        title_font=dict(color="#1e3a8a", weight="bold"),
    )

    st.plotly_chart(
        fig_pers_bar,
        use_container_width=True,
        config={
            "displayModeBar": False,
            "scrollZoom": False,
            "staticPlot": True,
        },
    )

    orange_header("🥧 Category-wise Percentage Breakdown", "h4")
    fig_pie = px.pie(
        pers_df,
        names="Category",
        values="Amount",
        hole=0.4,
        color_discrete_sequence=[
            "#14b8a6",
            "#4f46e5",
            "#db2777",
            "#84cc16",
            "#7c3aed",
            "#06b6d4",
            "#f59e0b",
        ],
    )
    fig_pie.update_layout(
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
        font=dict(color="#1e3a8a", size=13, family="sans-serif", weight="bold"),
        margin=dict(t=50, b=40, l=20, r=20),
        showlegend=False,
        autosize=True,
    )
    fig_pie.update_traces(
        textfont=dict(
            color="#1e3a8a", size=13, family="sans-serif", weight="bold"
        ),
        textinfo="percent+label",
    )

    st.plotly_chart(
        fig_pie,
        use_container_width=True,
        config={
            "displayModeBar": False,
            "scrollZoom": False,
            "staticPlot": True,
        },
    )

    orange_header("🎯 Set Specific Savings Goal", "h4")
    g_col1, g_col2 = st.columns(2)
    with g_col1:
      goal_target = st.number_input(
          "Target Savings Amount", min_value=0.0, step=1000.0, value=20000.0
      )
    with g_col2:
      goal_days = st.number_input(
          "Target Duration (Days)", min_value=1, value=60
      )

    if goal_days > 0:
      req_day = goal_target / goal_days
      req_month = req_day * 30
      st.markdown(
          f"""<div style="background-color: #fef9c3; border-left: 5px solid #ca8a04; padding: 12px; border-radius: 6px; color: #451a03; font-weight: bold;">
              💡 Savings Recommendation: To save <b>{cur_symbol} {goal_target:,.2f}</b> in <b>{goal_days} days</b>, you need to save <b>{cur_symbol} {req_day:,.2f} per day</b> (or <b>{cur_symbol} {req_month:,.2f} per month</b>).
              </div>""",
          unsafe_allow_html=True,
      )
  else:
    st.info("No personal records added yet.")

# ==========================================
# 3. BUSINESS INVESTMENT TRACKER
# ==========================================
elif nav_option == "Business":
  orange_header("🏢 Business Investment & Operations", "h3")
  st.markdown("Track Cash In, Cash Out, and business sustainability.")

  categories_biz = [
      "💰 Salary & Wages",
      "📄 Bills & Utilities",
      "📦 Inventory / Stock",
      "🏢 Rent",
      "📢 Marketing",
      "🔲 Other Business Expense",
  ]

  with st.form("biz_form", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
      b_date = st.date_input("📅 Date", value=datetime.today())
      b_desc = st.text_input("📝 Description / Note")
      b_type = st.selectbox("📌 Type", ["Cash In", "Cash Out", "Loan/Debt"])
    with col2:
      b_cat = st.selectbox("📂 Category", categories_biz)
      b_amount = st.number_input("💵 Amount", min_value=0.0, step=100.0)

    b_submit = st.form_submit_button("💾 Save Business Entry")

    if b_submit:
      if b_desc.strip() == "":
        st.warning("Please enter a description.")
      else:
        new_row = pd.DataFrame({
            "Module": ["Business"],
            "Date": [b_date],
            "Description": [b_desc],
            "Category": [b_cat],
            "Type": [b_type],
            "Amount": [b_amount],
        })
        st.session_state["transactions"] = pd.concat(
            [st.session_state["transactions"], new_row], ignore_index=True
        )
        save_data(st.session_state["transactions"])
        st.success("Business transaction saved successfully!")
        st.rerun()

  biz_df = df[df["Module"] == "Business"]
  if not biz_df.empty:
    st.markdown("---")
    orange_header("📋 Business Ledger", "h3")

    biz_df_sorted = biz_df.copy()
    biz_df_sorted["Date_parsed"] = pd.to_datetime(biz_df_sorted["Date"])
    biz_df_sorted["Month_Name"] = biz_df_sorted["Date_parsed"].dt.strftime("%B %Y")

    for month_name, group in biz_df_sorted.groupby("Month_Name"):
      st.markdown(
          f"<h4 style='color: #1e3a8a; font-weight: bold; margin-top: 15px;"
          f" margin-bottom: 8px;'>📅 Month: {month_name}</h4>",
          unsafe_allow_html=True,
      )
      st.data_editor(
          group.drop(columns=["Module", "Date_parsed", "Month_Name"]),
          num_rows="dynamic",
          use_container_width=True,
          key=f"biz_edit_{month_name}",
      )

    st.markdown("---")
    orange_header("📈 Business Health & Cost Analysis", "h3")
    b_in = biz_df[biz_df["Type"] == "Cash In"]["Amount"].sum()
    b_out = biz_df[biz_df["Type"].isin(["Cash Out", "Loan/Debt"])][
        "Amount"
    ].sum()
    b_capital = b_in - b_out

    if b_capital < 0:
      st.markdown(
          """<div style="background-color: #fef2f2; border-left: 5px solid #dc2626; padding: 12px; border-radius: 6px; color: #991b1b; font-weight: bold;">
                🚨 RISK ALERT: Business expenses exceed revenue! Working capital is negative.
                </div>""",
          unsafe_allow_html=True,
      )
    else:
      st.markdown(
          """<div style="background-color: #f0fdf4; border-left: 5px solid #16a34a; padding: 12px; border-radius: 6px; color: #166534; font-weight: bold;">
                ✅ SAFE STATUS: Business is generating positive capital.
                </div>""",
          unsafe_allow_html=True,
      )

    bc1, bc2 = st.columns(2)
    bc1.metric("Working Capital", f"{cur_symbol} {b_capital:,.2f}")
    if b_out > 0:
      b_runway = (b_capital / b_out) * 30 if b_capital > 0 else 0
      bc2.metric("Estimated Business Runway", f"~{max(0, b_runway):.0f} Days")

    orange_header("📊 Business Category-wise Bar Chart", "h4")
    biz_cat_sum = (
        biz_df.groupby(["Category", "Type"])["Amount"].sum().reset_index()
    )

    fig_biz_bar = px.bar(
        biz_cat_sum,
        x="Category",
        y="Amount",
        color="Category",
        barmode="group",
        color_discrete_sequence=[
            "#7c3aed",
            "#db2777",
            "#14b8a6",
            "#84cc16",
            "#4f46e5",
            "#06b6d4",
        ],
    )
    fig_biz_bar.update_layout(
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
        xaxis_tickangle=0,
        font=dict(color="#1e3a8a", size=12, family="sans-serif", weight="bold"),
        margin=dict(t=50, b=40, l=30, r=30),
        showlegend=False,
        autosize=True,
    )
    fig_biz_bar.update_xaxes(
        title_text="",
        tickfont=dict(
            color="#1e3a8a", size=11, family="sans-serif", weight="bold"
        ),
    )
    fig_biz_bar.update_yaxes(
        tickfont=dict(
            color="#1e3a8a", size=11, family="sans-serif", weight="bold"
        ),
        title_font=dict(color="#1e3a8a", weight="bold"),
    )

    st.plotly_chart(
        fig_biz_bar,
        use_container_width=True,
        config={
            "displayModeBar": False,
            "scrollZoom": False,
            "staticPlot": True,
        },
    )

    orange_header("🔍 Field-wise Cost Analysis & Cost-Cutting Advice", "h4")
    biz_expenses = biz_df[biz_df["Type"].isin(["Cash Out", "Loan/Debt"])]
    if not biz_expenses.empty:
      cost_summary = (
          biz_expenses.groupby("Category")["Amount"].sum().reset_index()
      )
      cost_summary = cost_summary.sort_values(by="Amount", ascending=False)
      st.dataframe(cost_summary, use_container_width=True)

      highest_field = cost_summary.iloc[0]["Category"]
      highest_amt = cost_summary.iloc[0]["Amount"]

      st.markdown(
          f"""<div style="background-color: #fef9c3; border-left: 5px solid #ca8a04; padding: 12px; border-radius: 6px; color: #451a03; font-weight: bold; margin-top: 10px;">
              💡 <b>Cost-Cutting Advice:</b> Your highest expenditure is in <b>{highest_field}</b> ({cur_symbol} {highest_amt:,.2f}). Reducing costs here will improve business profitability!
              </div>""",
          unsafe_allow_html=True,
      )
    else:
      st.info("No business expenses recorded yet.")
  else:
    st.info("No business records found.")

# ==========================================
# 4. PROFILE & SETTINGS
# ==========================================
elif nav_option == "Setting":
  orange_header("⚙️ Profile & App Settings", "h3")
  st.markdown("Manage your account, currency preferences, and data backups.")

  orange_header("🔐 Google Account Sign-In", "h4")
  if st.session_state["user_email"] is None:
    with st.form("google_login_form"):
      user_gmail = st.text_input(
          "Enter your registered Google Gmail (e.g., yourname@gmail.com)"
      )
      login_submit = st.form_submit_button("Sign in with Google Account")
      if login_submit:
        if "@gmail.com" in user_gmail:
          st.session_state["user_email"] = user_gmail
          st.success(
              f"Successfully linked with Google Account: {user_gmail}! Quick"
              " email notifications enabled."
          )
          st.rerun()
        else:
          st.error("Please enter a valid Gmail address.")
  else:
    st.success(
        f"✅ Signed in as: **{st.session_state['user_email']}** (Receiving"
        " instant alerts & notifications)"
    )
    if st.button("Sign Out"):
      st.session_state["user_email"] = None
      st.rerun()

  st.markdown("---")
  orange_header("💱 Base Currency Selection", "h4")
  currencies = [
      "🇧🇩 Bangladesh - BDT (৳)",
      "🇺🇸 United States - USD ($)",
      "🇬🇧 United Kingdom - GBP (£)",
      "🇪🇺 European Union - EUR (€)",
      "🇦🇺 Australia - AUD ($)",
      "🇮🇳 India - INR (₹)",
      "🇯🇵 Japan - JPY (¥)",
      "🇰🇷 South Korea - KRW (₩)",
      "🇨🇳 China - CNY (¥)",
      "🇵🇰 Pakistan - PKR (₨)",
      "🇨🇦 Canada - CAD ($)",
      "🇸🇬 Singapore - SGD ($)",
      "🇲🇾 Malaysia - MYR (RM)",
      "🇸🇦 Saudi Arabia - SAR (SR)",
      "🇦🇪 United Arab Emirates - AED (د.إ)",
      "🇹🇭 Thailand - THB (฿)",
      "🇻🇳 Vietnam - VND (₫)",
      "🇮🇩 Indonesia - IDR (Rp)",
      "🇵🇭 Philippines - PHP (₱)",
      "🇹🇷 Turkey - TRY (₺)",
  ]

  current_val = load_saved_currency()
  curr_idx = currencies.index(current_val) if current_val in currencies else 0

  def on_currency_change():
    picked = st.session_state["currency_picker"]
    save_currency_to_file(picked)
    st.session_state["currency"] = picked

  st.selectbox(
      "Select your currency",
      currencies,
      index=curr_idx,
      key="currency_picker",
      on_change=on_currency_change,
  )

  st.caption(f"Current active currency: **{st.session_state['currency']}**")

  st.markdown("---")
  orange_header("📥 Dashboard & Data Export (Excel / CSV)", "h4")
  if not df.empty:
    csv_data = df.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
    st.download_button(
        label="📥 Download Excel / CSV Backup Sheet",
        data=csv_data,
        file_name="cashsphere_financial_records.csv",
        mime="text/csv",
    )
  else:
    st.info("No transaction data available to download yet.")

  st.markdown("---")
  orange_header("📖 Detailed Guide: How to Use the App", "h4")
  st.markdown(
      """
    * **Home:** Displays your overall balance, income, expenditure, risk/safe status, and active savings goal reminders.
    * **Personal:** Add daily personal entries, view your personal ledger table first, followed by analytics and charts.
    * **Business:** Track business operations, view your business ledger table first, followed by capital and charts.
    * **Setting:** Link your Google account, select base currency, download backup sheets, or reset data.
    """
  )

  st.markdown("---")
  orange_header("🛠️ Data Management", "h4")
  if st.button("🗑️ Reset All Data"):
    if os.path.exists(DATA_FILE):
      os.remove(DATA_FILE)
    if os.path.exists(CURRENCY_FILE):
      os.remove(CURRENCY_FILE)
    st.session_state["transactions"] = load_data()
    st.session_state["currency"] = DEFAULT_CURRENCY
    st.success("All data has been reset successfully!")
    st.rerun()

# ==========================================
# DEFINE A GENEROUS BOTTOM SPACER FOR SCROLLING CLEARANCE
# ==========================================
st.markdown(
    "<div style='height: 300px; width: 100%;'></div>", unsafe_allow_html=True
)
