from pathlib import Path
import ast
import sys

import pandas as pd
import streamlit as st

# ---------------------------------------------------------
# PROJECT PATHS
# ---------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.credit_risk_engine import assess_credit_risk
from src.matching_engine import assess_applicant

DATA = ROOT / "data"
RAW = DATA / "raw"
PROCESSED = DATA / "processed"

APPLICANTS_FILE = RAW / "Doctor_CA_Applicant_Credit_Risk_Dataset_V2.xlsx"
NEW_APPLICANTS_FILE = RAW / "New_Applicant_Records.xlsx"
NEW_MATCHES_FILE = PROCESSED / "New_Applicant_Matching_Results.xlsx"

st.set_page_config(
    page_title="Credit Risk Workspace",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------
# MINIMAL DESIGN
# ---------------------------------------------------------
st.markdown("""
<style>
    :root {
        --navy: #14283F;
        --teal: #087F8C;
        --muted: #64748B;
        --line: #E2E8F0;
        --surface: #F5F8FA;
    }

    .stApp { background: #FFFFFF; }

    .block-container {
        max-width: 1450px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    [data-testid="stSidebar"] {
        background: #F4F7F9;
        border-right: 1px solid var(--line);
    }

    [data-testid="stSidebar"] .block-container {
        padding-top: 2rem;
    }

    h1, h2, h3 { color: var(--navy); letter-spacing: -0.035em; }
    p, label { color: #334155; }

    .brand {
        font-size: 1.35rem;
        font-weight: 750;
        color: var(--navy);
        letter-spacing: -0.05em;
    }

    .eyebrow {
        color: var(--teal);
        font-size: 0.72rem;
        font-weight: 750;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        margin-bottom: 0.45rem;
    }

    .page-title {
        color: var(--navy);
        font-size: clamp(2rem, 4vw, 3rem);
        font-weight: 750;
        letter-spacing: -0.055em;
        line-height: 1.12;
        margin: 0 0 0.4rem;
    }

    .subtitle {
        color: var(--muted);
        font-size: 1rem;
        margin-bottom: 1.6rem;
    }

    .section-label {
        font-size: 0.78rem;
        color: var(--muted);
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin: 1.3rem 0 0.7rem;
    }

    .metric-card {
        border: 1px solid var(--line);
        border-radius: 15px;
        background: #FFFFFF;
        padding: 1.15rem 1.2rem;
        min-height: 110px;
    }

    .metric-label {
        font-size: 0.83rem;
        color: var(--muted);
        font-weight: 600;
    }

    .metric-value {
        font-size: 1.75rem;
        color: var(--navy);
        font-weight: 750;
        letter-spacing: -0.05em;
        margin-top: 0.35rem;
    }

    .profile {
        background: #F5F8FA;
        border: 1px solid var(--line);
        border-radius: 18px;
        padding: 1.4rem 1.5rem;
        margin: 0.5rem 0 1rem;
    }

    .profile-title {
        color: var(--navy);
        font-size: 1.65rem;
        font-weight: 750;
        letter-spacing: -0.04em;
    }

    .profile-meta {
        color: var(--muted);
        margin-top: 0.3rem;
    }

    .badge {
        display: inline-block;
        padding: 0.35rem 0.75rem;
        border-radius: 30px;
        font-size: 0.8rem;
        font-weight: 650;
        margin-top: 0.8rem;
    }

    .good { background: #DCFCE7; color: #166534; }
    .warn { background: #FEF3C7; color: #92400E; }
    .risk { background: #FEE2E2; color: #991B1B; }
    .neutral { background: #E2E8F0; color: #334155; }

    .match-card {
        border: 1px solid var(--line);
        border-radius: 15px;
        padding: 1.15rem;
        margin-bottom: 0.7rem;
        background: #FFFFFF;
    }

    .match-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: var(--navy);
    }

    [data-testid="stForm"] {
        border: 1px solid var(--line);
        border-radius: 16px;
        padding: 1.4rem;
    }

    .stButton > button, .stDownloadButton > button,
    .stFormSubmitButton > button {
        border-radius: 9px;
        font-weight: 600;
    }

    .stButton > button[kind="primary"],
    .stFormSubmitButton > button[kind="primary"] {
        background: var(--teal);
        border-color: var(--teal);
        color: white;
    }

    [data-testid="stExpander"] {
        border-radius: 12px;
        border-color: var(--line);
    }

    hr { border-color: var(--line); }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# DISPLAY AND DATA HELPERS
# ---------------------------------------------------------
def esc(value):
    import html
    return html.escape(str(value))


def clean(value, fallback="Not provided"):
    if value is None:
        return fallback
    if isinstance(value, (list, dict, tuple)):
        return value
    if pd.isna(value):
        return fallback
    return value


def money(value):
    try:
        return f"₹{float(value):,.0f}"
    except (ValueError, TypeError):
        return "—"


def percent(value):
    try:
        return f"{float(value):.1f}%"
    except (ValueError, TypeError):
        return "—"


def heading(kicker, title, subtitle):
    st.markdown(
        f'<div class="eyebrow">{esc(kicker)}</div>'
        f'<div class="page-title">{esc(title)}</div>'
        f'<div class="subtitle">{esc(subtitle)}</div>',
        unsafe_allow_html=True,
    )


def section(title):
    st.markdown(
        f'<div class="section-label">{esc(title)}</div>',
        unsafe_allow_html=True,
    )


def metric(label, value):
    st.markdown(
        f'<div class="metric-card">'
        f'<div class="metric-label">{esc(label)}</div>'
        f'<div class="metric-value">{esc(value)}</div></div>',
        unsafe_allow_html=True,
    )


def status_class(status):
    s = str(status).lower()
    if "not a match" in s or "high risk" in s:
        return "risk"
    if "low risk" in s or "potential match" in s:
        return "good"
    if "review" in s or "insufficient" in s:
        return "warn"
    return "neutral"


def badge(status):
    return (
        f'<span class="badge {status_class(status)}">'
        f'{esc(status)}</span>'
    )


def as_list(value):
    if isinstance(value, (list, tuple)):
        return list(value)
    if value is None:
        return []
    if isinstance(value, str):
        try:
            parsed = ast.literal_eval(value)
            if isinstance(parsed, (list, tuple)):
                return list(parsed)
        except (ValueError, SyntaxError):
            pass
        return [value] if value.strip() else []
    return []


def read_excel(path):
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_excel(path, dtype={"Applicant_ID": str})
    df.columns = df.columns.str.strip()
    if "Applicant_ID" in df:
        df["Applicant_ID"] = df["Applicant_ID"].astype(str).str.strip()
    return df


def load_applicants():
    frames = [
        read_excel(APPLICANTS_FILE),
        read_excel(NEW_APPLICANTS_FILE),
    ]
    frames = [df for df in frames if not df.empty]
    if not frames:
        return pd.DataFrame()
    return (
        pd.concat(frames, ignore_index=True)
        .drop_duplicates("Applicant_ID", keep="last")
        .reset_index(drop=True)
    )


def load_saved_matches():
    return read_excel(NEW_MATCHES_FILE)


def applicant_dict(row):
    result = row.to_dict() if isinstance(row, pd.Series) else dict(row)
    for key, value in result.items():
        if value is None or (
            not isinstance(value, (list, dict, tuple)) and pd.isna(value)
        ):
            result[key] = None
    return result


def assess(row):
    return assess_credit_risk(applicant_dict(row))


def matching_input(row, assessment):
    # Keep the original applicant fields as well as the risk results.
    return {**applicant_dict(row), **assessment}


def run_matching(row, assessment):
    result = assess_applicant(matching_input(row, assessment))
    if isinstance(result, pd.DataFrame):
        return result
    return pd.DataFrame(result)


def save_excel_rows(path, new_rows, replace_id=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    old = read_excel(path)

    if replace_id is not None and "Applicant_ID" in old:
        old = old[old["Applicant_ID"].astype(str) != str(replace_id)]

    combined = pd.concat([old, new_rows], ignore_index=True)
    combined.to_excel(path, index=False)


def next_id(df):
    existing = set(df["Applicant_ID"].astype(str)) if not df.empty else set()
    i = 1
    while f"NEW_{i:04d}" in existing:
        i += 1
    return f"NEW_{i:04d}"


def applicant_label(row):
    return (
        f"{row['Applicant_ID']}  ·  "
        f"{clean(row.get('Profession'), 'Applicant')}  ·  "
        f"{clean(row.get('City'), '—')}"
    )


def select_applicant(df, key):
    if df.empty:
        st.info("No applicants found.")
        return None

    ids = df["Applicant_ID"].astype(str).tolist()
    labels = {
        str(row["Applicant_ID"]): applicant_label(row)
        for _, row in df.iterrows()
    }

    preferred = st.session_state.get("selected_applicant")
    index = ids.index(preferred) if preferred in ids else 0

    selected = st.selectbox(
        "Select applicant",
        ids,
        index=index,
        format_func=lambda x: labels[x],
        key=key,
    )
    st.session_state["selected_applicant"] = selected
    return df[df["Applicant_ID"].astype(str) == selected].iloc[0]


def show_factors(title, values):
    st.markdown(f"**{title}**")
    items = as_list(values)
    if items:
        for item in items:
            st.write(f"• {item}")
    else:
        st.caption("None identified.")


def show_profile(row, result):
    status = result.get("Overall_Credit_Screening", "Not assessed")
    st.markdown(
        f'<div class="profile">'
        f'<div class="eyebrow">Applicant profile</div>'
        f'<div class="profile-title">{esc(row["Applicant_ID"])}</div>'
        f'<div class="profile-meta">'
        f'{esc(clean(row.get("Profession")))} · '
        f'{esc(clean(row.get("City")))}, {esc(clean(row.get("State")))}'
        f'</div>{badge(status)}</div>',
        unsafe_allow_html=True,
    )


def show_risk_metrics(result):
    cols = st.columns(3)
    with cols[0]:
        metric("Current FOIR", percent(result.get("Current_FOIR")))
    with cols[1]:
        metric("Post-loan FOIR", percent(result.get("Post_Loan_FOIR")))
    with cols[2]:
        metric("Remaining income", money(result.get("Remaining_Income")))


def show_matches(matches):
    if matches.empty:
        st.info("No lender results are available for this applicant.")
        return

    status_col = "Overall_Lender_Matching"
    if status_col not in matches:
        st.warning("The matching results do not contain a status column.")
        st.dataframe(matches, use_container_width=True)
        return

    statuses = sorted(matches[status_col].dropna().astype(str).unique())
    chosen = st.multiselect(
        "Filter by matching status",
        statuses,
        default=statuses,
        key="match_status_filter",
    )

    filtered = matches[matches[status_col].astype(str).isin(chosen)].copy()

    a, b, c = st.columns(3)
    with a:
        metric("Products assessed", len(matches))
    with b:
        metric(
            "Potential matches",
            int(matches[status_col].astype(str).str.contains(
                "Potential Match", case=False, na=False
            ).sum()),
        )
    with c:
        metric("Showing", len(filtered))

    section("Lender results")

    if filtered.empty:
        st.info("No results match the selected filters.")
        return

    detail_cols = [
        "Product_Fit_Assessment",
        "Age_Eligibility_Assessment",
        "CIBIL_Eligibility_Assessment",
        "Experience_Assessment",
        "Loan_Amount_Assessment",
        "Loan_Tenure_Assessment",
        "Verification_Status",
    ]

    for _, item in filtered.iterrows():
        lender = clean(item.get("Lender_Name"), "Lender")
        product = clean(item.get("Product_Name"), "Product")
        status = clean(item.get(status_col), "Not assessed")

        st.markdown(
            f'<div class="match-card">'
            f'<div class="match-title">{esc(lender)}</div>'
            f'<div class="profile-meta">{esc(product)}</div>'
            f'{badge(status)}</div>',
            unsafe_allow_html=True,
        )

        with st.expander(f"View eligibility details · {product}"):
            for col in detail_cols:
                if col in item.index:
                    st.write(
                        f"**{col.replace('_', ' ')}:** "
                        f"{clean(item[col])}"
                    )

    st.download_button(
        "Download filtered results (CSV)",
        filtered.to_csv(index=False).encode("utf-8"),
        file_name="lender_matching_results.csv",
        mime="text/csv",
    )

def open_lender_matching():
    st.session_state["navigation"] = "Lender Matching"

# ---------------------------------------------------------
# SIDEBAR NAVIGATION
# ---------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="brand">◈ Risk Workspace</div>', unsafe_allow_html=True)
    st.caption("Credit assessment & lender matching")
    st.divider()

    page = st.radio(
        "Workspace",
        ["Applicant Review", "New Application", "Lender Matching"],
        label_visibility="collapsed",
        key="navigation",
    )

    st.divider()
    st.caption("Decision support workspace")
    st.caption("Screening results require verification.")

try:
    applicants = load_applicants()
except Exception as exc:
    st.error(f"Could not load applicant records: {exc}")
    st.stop()


# ---------------------------------------------------------
# PAGE 1: APPLICANT REVIEW
# ---------------------------------------------------------
if page == "Applicant Review":
    heading(
        "Credit assessment",
        "Applicant Review",
        "Explore applicant profiles and review credit risk indicators.",
    )

    if applicants.empty:
        st.warning(f"No applicant records found at: {APPLICANTS_FILE}")
        st.stop()

    with st.container(border=True):
        f1, f2, f3 = st.columns([1.5, 1, 1])
        with f1:
            search = st.text_input(
                "Search applicants",
                placeholder="Applicant ID, city or state",
            )
        with f2:
            professions = sorted(
                applicants["Profession"].dropna().astype(str).unique()
            ) if "Profession" in applicants else []
            profession = st.selectbox("Profession", ["All"] + professions)
        with f3:
            states = sorted(
                applicants["State"].dropna().astype(str).unique()
            ) if "State" in applicants else []
            state = st.selectbox("State", ["All"] + states)

    filtered = applicants.copy()

    if profession != "All":
        filtered = filtered[filtered["Profession"].astype(str) == profession]
    if state != "All":
        filtered = filtered[filtered["State"].astype(str) == state]
    if search.strip():
        cols = [c for c in ["Applicant_ID", "City", "State", "Profession"]
                if c in filtered]
        mask = filtered[cols].astype(str).apply(
            lambda col: col.str.contains(search.strip(), case=False, regex=False)
        ).any(axis=1)
        filtered = filtered[mask]

    st.caption(f"{len(filtered)} of {len(applicants)} applicants")
    row = select_applicant(filtered, "review_applicant")
    if row is None:
        st.stop()

    try:
        result = assess(row)
    except Exception as exc:
        st.error(f"Credit assessment failed: {exc}")
        st.stop()

    show_profile(row, result)
    show_risk_metrics(result)

    tab1, tab2, tab3 = st.tabs([
        "Risk assessment", "Financial profile", "Applicant details"
    ])

    with tab1:
        section("Assessment breakdown")
        left, right = st.columns(2)
        with left:
            st.markdown("**Credit behaviour**")
            st.write(result.get("Credit_Behaviour_Assessment", "—"))
        with right:
            st.markdown("**Repayment capacity**")
            st.write(result.get("Repayment_Capacity_Assessment", "—"))

        st.divider()
        c1, c2, c3 = st.columns(3)
        with c1:
            show_factors("Positive factors", result.get("Positive_Factors"))
        with c2:
            show_factors("Risk concerns", result.get("Risk_Concerns"))
        with c3:
            show_factors("Information gaps", result.get("Information_Gaps"))

    with tab2:
        section("Income and obligations")
        c1, c2, c3 = st.columns(3)
        with c1:
            metric("Annual income", money(row.get("Annual_Income")))
        with c2:
            metric("Monthly net income", money(row.get("Monthly_Net_Income")))
        with c3:
            metric("Existing EMI", money(row.get("Total_Existing_EMI")))

        section("Loan request")
        c1, c2, c3 = st.columns(3)
        with c1:
            metric("Requested amount", money(row.get("Requested_Loan_Amount")))
        with c2:
            metric("Proposed EMI", money(row.get("Proposed_EMI")))
        with c3:
            metric("Tenure", f'{clean(row.get("Requested_Tenure_Months"), "—")} months')

    with tab3:
        details = pd.DataFrame({
            "Field": [c.replace("_", " ") for c in row.index],
            "Value": [str(clean(v, "—")) for v in row.values],
        })
        st.dataframe(details, hide_index=True, use_container_width=True)

    st.divider()
    if st.button(
        "Find lender matches →",
        type="primary",
        on_click=open_lender_matching,
    ):
        st.session_state["selected_applicant"] = str(row["Applicant_ID"])
        st.session_state["navigation"] = "Lender Matching"
        st.rerun()


# ---------------------------------------------------------
# PAGE 2: NEW APPLICATION
# ---------------------------------------------------------
elif page == "New Application":
    heading(
        "Applicant intake",
        "New Application",
        "Enter applicant information, assess credit risk, and save the record.",
    )

    st.caption("Complete the required fields. Leave unknown DPD counts blank.")

    with st.form("new_application", clear_on_submit=False):
        section("01 / Applicant profile")
        a, b, c = st.columns(3)

        with a:
            applicant_id = st.text_input("Applicant ID", value=next_id(applicants))
            profession = st.selectbox("Profession", ["Doctor", "CA"])
            age = st.number_input("Age", min_value=18, max_value=100, value=35)

        with b:
            state = st.text_input("State")
            city = st.text_input("City")
            qualification = st.selectbox(
                "Qualification",
                ["MBBS", "BDS", "MD", "MS", "DM", "MCh", "CA", "Other"],
            )

        with c:
            registration = st.selectbox(
                "Registration status",
                ["Active", "Registered", "Inactive", "Not Registered"],
            )
            experience = st.number_input(
                "Experience (years)", 0.0, 70.0, 5.0, 0.5
            )
            practice = st.selectbox(
                "Practice type",
                [
                    "Private Practice",
                    "Hospital Employment",
                    "Clinic",
                    "Consultancy",
                    "CA Firm",
                    "Corporate Employment",
                    "Other",
                ],
            )
            vintage = st.number_input(
                "Business vintage (years)", 0.0, 70.0, 3.0, 0.5
            )

        st.divider()
        section("02 / Income profile")
        a, b, c = st.columns(3)

        with a:
            annual = st.number_input(
                "Annual income (₹)", min_value=0, value=1200000, step=10000
            )

        with b:
            monthly = st.number_input(
                "Monthly net income (₹)", min_value=0, value=85000, step=1000
            )

        with c:
            income_source = st.selectbox(
                "Income source",
                [
                    "Professional Practice",
                    "Salary",
                    "Consultancy Fees",
                    "Firm Profits",
                    "Mixed Income",
                    "Other",
                ],
            )
            stability = st.selectbox(
                "Income stability", ["Stable", "Moderate", "Variable"]
            )

        st.divider()
        section("03 / Credit behaviour")
        a, b, c = st.columns(3)

        with a:
            cibil = st.number_input(
                "CIBIL score", min_value=0, max_value=900, value=750
            )
            loans = st.number_input("Active loan count", min_value=0, value=1)

        with b:
            outstanding = st.number_input(
                "Total loan outstanding (₹)",
                min_value=0,
                value=200000,
                step=10000,
            )
            existing_emi = st.number_input(
                "Total existing EMI (₹)",
                min_value=0,
                value=10000,
                step=1000,
            )

        with c:
            utilization = st.number_input(
                "Card utilization (%)", 0.0, 100.0, 25.0, 1.0
            )
            enquiries = st.number_input(
                "Recent credit enquiries", min_value=0, value=1
            )

        a, b, c = st.columns(3)

        with a:
            dpd30 = st.text_input("DPD 30 count", value="0")
        with b:
            dpd60 = st.text_input("DPD 60 count", value="0")
        with c:
            dpd90 = st.text_input("DPD 90 count", value="0")

        st.divider()
        section("04 / Loan request")
        a, b, c = st.columns(3)

        with a:
            amount = st.number_input(
                "Requested loan amount (₹)",
                min_value=1,
                value=500000,
                step=10000,
            )

        with b:
            tenure = st.number_input(
                "Requested tenure (months)", min_value=1, value=36
            )

        with c:
            proposed_emi = st.number_input(
                "Proposed EMI (₹)", min_value=0, value=18000, step=1000
            )

        purpose = st.selectbox(
            "Loan purpose",
            [
                "Business Expansion",
                "Equipment Purchase",
                "Clinic Setup",
                "Working Capital",
                "Personal Loan",
                "Home Purchase",
                "Debt Consolidation",
                "Other",
            ],
        )

        submitted = st.form_submit_button(
            "Assess & save application",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        def parse_dpd(text):
            if not text.strip():
                return None
            value = int(text)
            if value < 0:
                raise ValueError("DPD counts cannot be negative.")
            return value

        try:
            if not applicant_id.strip():
                raise ValueError("Enter an applicant ID.")

            if applicant_id.strip() in set(applicants.get("Applicant_ID", [])):
                raise ValueError("This applicant ID already exists. Use a unique ID.")

            record = {
                "Applicant_ID": applicant_id.strip(),
                "Profession": profession,
                "Age": age,
                "State": state.strip(),
                "City": city.strip(),
                "Qualification": qualification,
                "Registration_Status": registration,
                "Experience_Years": experience,
                "Practice_Type": practice,
                "Business_Vintage_Years": vintage,
                "Annual_Income": annual,
                "Monthly_Net_Income": monthly,
                "Income_Source": income_source,
                "Income_Stability": stability,
                "CIBIL_Score": cibil,
                "Active_Loan_Count": loans,
                "Total_Loan_Outstanding": outstanding,
                "Total_Existing_EMI": existing_emi,
                "Credit_Card_Utilization": utilization,
                "Recent_Credit_Enquiries": enquiries,
                "DPD_30_Count": parse_dpd(dpd30),
                "DPD_60_Count": parse_dpd(dpd60),
                "DPD_90_Count": parse_dpd(dpd90),
                "Requested_Loan_Amount": amount,
                "Requested_Tenure_Months": tenure,
                "Proposed_EMI": proposed_emi,
                "Loan_Purpose": purpose,
            }

            result = assess_credit_risk(record)
            save_excel_rows(NEW_APPLICANTS_FILE, pd.DataFrame([record]))

            st.session_state["selected_applicant"] = record["Applicant_ID"]
            st.success("Application saved successfully.")
            show_profile(pd.Series(record), result)
            show_risk_metrics(result)

            st.button(
                "Continue to lender matching →",
                type="primary",
                on_click=open_lender_matching,
            )

        except Exception as exc:
            st.error(f"Application could not be saved: {exc}")


# ---------------------------------------------------------
# PAGE 3: LENDER MATCHING
# ---------------------------------------------------------
elif page == "Lender Matching":
    heading(
        "Product eligibility",
        "Lender Matching",
        "Compare product eligibility and inspect the reasons behind each result.",
    )

    if applicants.empty:
        st.info("Add an applicant before running lender matching.")
        st.stop()

    row = select_applicant(applicants, "matching_applicant")
    if row is None:
        st.stop()

    applicant_id = str(row["Applicant_ID"])

    try:
        result = assess(row)
    except Exception as exc:
        st.error(f"Credit assessment failed: {exc}")
        st.stop()

    show_profile(row, result)

    saved = load_saved_matches()
    matches = pd.DataFrame()

    if not saved.empty and "Applicant_ID" in saved:
        matches = saved[saved["Applicant_ID"].astype(str) == applicant_id].copy()

    # Keep freshly calculated results available while navigating the dashboard.
    cache = st.session_state.setdefault("matching_results", {})
    if applicant_id in cache:
        matches = cache[applicant_id]

    c1, c2 = st.columns([1, 3])
    with c1:
        run = st.button("Run matching", type="primary", use_container_width=True)
    with c2:
        st.caption("Assess this applicant against the lender product criteria.")

    if run:
        try:
            with st.spinner("Assessing lender products..."):
                matches = run_matching(row, result)

            if not matches.empty:
                matches["Applicant_ID"] = applicant_id
                cache[applicant_id] = matches
                st.session_state["matching_results"] = cache

                try:
                    save_excel_rows(
                        NEW_MATCHES_FILE, matches, replace_id=applicant_id
                    )
                    st.success("Matching results calculated and saved.")
                except Exception as exc:
                    st.warning(f"Results calculated but could not be saved: {exc}")
            else:
                st.info("The matching engine returned no products.")

        except Exception as exc:
            st.error(f"Lender matching failed: {exc}")

    st.divider()
    show_matches(matches)