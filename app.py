
import streamlit as st
import pandas as pd
from io import BytesIO

from data.standardise import load_all_reports
from data.validate import validate_reports
from data.sample_issues import add_demo_issues
from data.programme import (
    PROGRAMME,
    PARTNERS,
    INDICATORS,
    REPORTING_MONTHS,
)


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="CRBNP | Programme Reporting",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# APPLICATION STYLING
# ==================================================

st.markdown("""
<style>
    .stApp {
        background-color: #F5F6F7;
    }

    h1, h2, h3 {
        color: #183247;
    }

    [data-testid="stSidebar"] {
        background-color: #183247;
    }

    [data-testid="stSidebar"] * {
        color: white;
    }

    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #DDE2E6;
        padding: 16px;
        border-radius: 4px;
    }

    .block-container {
        padding-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)


# ==================================================
# LOAD PROGRAMME DATA
# ==================================================

raw_data = load_all_reports()

demo_data = add_demo_issues(raw_data)

issues = validate_reports(demo_data)


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("CRBNP")

st.sidebar.caption("Programme reporting system")

st.sidebar.divider()

page = st.sidebar.radio(
    "Programme information",
    [
        "Report consolidation",
        "Data quality",
        "Programme dashboard"
    ]
)

st.sidebar.divider()

st.sidebar.caption(
    "Sample programme | January – April 2026"
)


# ==================================================
# MAIN HEADER
# ==================================================

st.title(PROGRAMME["name"])

st.caption(
    "Partner reporting, data quality and programme performance"
)

st.info(
    "Demonstration environment. All partners, programme records "
    "and reporting figures are fictional. Programme targets are illustrative."
)

st.divider()


# ==================================================
# PAGE 1: REPORT CONSOLIDATION
# ==================================================

if page == "Report consolidation":

    st.header("Report consolidation")

    st.write(
        "Partners submit programme information using different "
        "reporting formats. The examples below show the original "
        "submissions and how they are brought into one structure."
    )

    st.subheader("Original partner submissions")

    tab1, tab2, tab3 = st.tabs([
        "Garissa | Excel format",
        "Kitui | Kobo export",
        "Turkana | Partner format"
    ])

    with tab1:

        garissa = pd.read_csv(
            "data/partner_reports/garissa_partner.csv"
        )

        st.caption("Northern Community Support Initiative")

        st.dataframe(
            garissa,
            use_container_width=True,
            hide_index=True
        )

    with tab2:

        kitui = pd.read_csv(
            "data/partner_reports/kitui_kobo.csv"
        )

        st.caption("Kitui Development Network")

        st.dataframe(
            kitui,
            use_container_width=True,
            hide_index=True
        )

    with tab3:

        turkana = pd.read_csv(
            "data/partner_reports/turkana_partner.csv",
            thousands=","
        )

        st.caption("Turkana Community Action")

        st.dataframe(
            turkana,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    st.subheader("Consolidated reporting data")

    st.write(
        "The original submissions are mapped into a common "
        "structure for programme monitoring and reporting."
    )

    st.metric(
        "Standardised records",
        len(raw_data)
    )

    st.dataframe(
        raw_data,
        use_container_width=True,
        hide_index=True
    )


# ==================================================
# PAGE 2: DATA QUALITY
# ==================================================

elif page == "Data quality":

    st.header("Data quality")

    st.write(
        "Review data-quality findings, identify recurring issues "
        "and prioritise follow-up with implementing partners."
    )

    # ----------------------------------------------
    # PREPARE ISSUE DATA
    # ----------------------------------------------

    issues_view = issues.copy()

    partner_counties = {
        partner["name"]: partner["county"]
        for partner in PARTNERS
    }

    issues_view["County"] = (
        issues_view["County"]
        .replace("", pd.NA)
        .fillna(
            issues_view["Partner"].map(partner_counties)
        )
    )

    # ----------------------------------------------
    # CLASSIFY ISSUE TYPES
    # ----------------------------------------------

    def classify_issue(issue):

        issue = str(issue).lower()

        if "duplicate" in issue:
            return "Duplicate records"

        elif "missing values" in issue:
            return "Missing values"

        elif "negative" in issue:
            return "Invalid figures"

        elif "exceeds 150%" in issue:
            return "Unusual figures"

        elif "missing indicator" in issue:
            return "Missing submissions"

        elif "late monthly" in issue:
            return "Late reports"

        elif "monthly report not received" in issue:
            return "Missing reports"

        else:
            return "Other"

    issues_view["Issue type"] = (
        issues_view["Issue"].apply(classify_issue)
    )

    # ----------------------------------------------
    # SUMMARY METRICS
    # ----------------------------------------------

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Total issues",
            len(issues_view)
        )

    with col2:

        st.metric(
            "High severity",
            len(
                issues_view[
                    issues_view["Severity"] == "High"
                ]
            )
        )

    with col3:

        st.metric(
            "Medium severity",
            len(
                issues_view[
                    issues_view["Severity"] == "Medium"
                ]
            )
        )

    st.divider()

    # ----------------------------------------------
    # FILTER FINDINGS
    # ----------------------------------------------

    st.subheader("Filter findings")

    filter1, filter2 = st.columns(2)

    with filter1:

        counties = sorted(
            issues_view["County"].dropna().unique()
        )

        selected_counties = st.multiselect(
            "County",
            counties,
            default=counties,
            key="quality_counties"
        )

    with filter2:

        partners = sorted(
            issues_view["Partner"].dropna().unique()
        )

        selected_partners = st.multiselect(
            "Implementing partner",
            partners,
            default=partners,
            key="quality_partners"
        )

    filter3, filter4 = st.columns(2)

    with filter3:

        severities = ["High", "Medium"]

        selected_severities = st.multiselect(
            "Severity",
            severities,
            default=severities,
            key="quality_severities"
        )

    with filter4:

        issue_types = sorted(
            issues_view["Issue type"].unique()
        )

        selected_issue_types = st.multiselect(
            "Issue type",
            issue_types,
            default=issue_types,
            key="quality_issue_types"
        )

    filtered_issues = issues_view[
        issues_view["County"].isin(selected_counties)
        & issues_view["Partner"].isin(selected_partners)
        & issues_view["Severity"].isin(selected_severities)
        & issues_view["Issue type"].isin(selected_issue_types)
    ].copy()

    st.divider()

    # ----------------------------------------------
    # FINDINGS OVERVIEW
    # ----------------------------------------------

    st.subheader("Findings overview")

    if not filtered_issues.empty:

        issue_summary = (
            filtered_issues["Issue type"]
            .value_counts()
            .rename_axis("Issue type")
            .reset_index(name="Number of findings")
        )

        st.bar_chart(
            issue_summary.set_index("Issue type")
        )

    else:

        st.info(
            "No findings match the selected filters."
        )

    st.divider()

    # ----------------------------------------------
    # DETAILED FINDINGS
    # ----------------------------------------------

    st.subheader("Detailed findings")

    st.caption(
        f"{len(filtered_issues)} findings match the selected filters."
    )

    display_columns = [
        "Partner",
        "County",
        "Reporting Month",
        "Indicator",
        "Issue",
        "Severity",
        "Action",
    ]

    st.dataframe(
        filtered_issues[display_columns],
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # ----------------------------------------------
    # EXPORT FINDINGS TO EXCEL
    # ----------------------------------------------

    st.subheader("Export findings")

    if not filtered_issues.empty:

        export_buffer = BytesIO()

        with pd.ExcelWriter(
            export_buffer,
            engine="openpyxl"
        ) as writer:

            filtered_issues[display_columns].to_excel(
                writer,
                sheet_name="Quality Findings",
                index=False
            )

        st.download_button(
            label="Download findings as Excel",
            data=export_buffer.getvalue(),
            file_name="CRBNP_Data_Quality_Findings.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    else:

        st.caption(
            "There are no findings to export for the selected filters."
        )


# ==================================================
# PAGE 3: PROGRAMME DASHBOARD
# ==================================================

elif page == "Programme dashboard":

    st.header("Programme performance")

    st.write(
        "Explore partner reporting, programme achievements "
        "and outstanding information across the three counties."
    )

    # ----------------------------------------------
    # OVERALL REPORTING COMPLETENESS
    # ----------------------------------------------

    expected_records = (
        len(PARTNERS)
        * len(REPORTING_MONTHS)
        * len(INDICATORS)
    )

    submitted_records = len(raw_data)

    reporting_rate = (
        submitted_records / expected_records * 100
        if expected_records else 0
    )

    st.subheader("Overall reporting completeness")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Expected submissions",
            expected_records
        )

    with col2:

        st.metric(
            "Records received",
            submitted_records
        )

    with col3:

        st.metric(
            "Reporting completeness",
            f"{reporting_rate:.1f}%"
        )

    st.divider()

    # ----------------------------------------------
    # DASHBOARD FILTERS
    # ----------------------------------------------

    st.subheader("Explore programme data")

    filter_col1, filter_col2, filter_col3 = st.columns(3)

    county_options = sorted(
        raw_data["County"].dropna().unique()
    )

    partner_options = sorted(
        raw_data["Partner"].dropna().unique()
    )

    with filter_col1:

        selected_counties = st.multiselect(
            "County",
            options=county_options,
            default=county_options,
            key="dashboard_counties"
        )

    with filter_col2:

        selected_partners = st.multiselect(
            "Implementing partner",
            options=partner_options,
            default=partner_options,
            key="dashboard_partners"
        )

    with filter_col3:

        selected_indicator = st.selectbox(
            "Programme indicator",
            options=INDICATORS,
            key="dashboard_indicator"
        )

    filtered_data = raw_data[
        raw_data["County"].isin(selected_counties)
        & raw_data["Partner"].isin(selected_partners)
        & (raw_data["Indicator"] == selected_indicator)
    ].copy()

    partner_filter_data = raw_data[
        raw_data["County"].isin(selected_counties)
        & raw_data["Partner"].isin(selected_partners)
    ].copy()

    st.divider()

    # ----------------------------------------------
    # REPORTING BY PARTNER
    # ----------------------------------------------

    st.subheader("Reporting by partner")

    partner_summary = []

    for partner in PARTNERS:

        partner_name = partner["name"]

        if partner_name not in selected_partners:
            continue

        if partner["county"] not in selected_counties:
            continue

        received = len(
            partner_filter_data[
                partner_filter_data["Partner"] == partner_name
            ]
        )

        expected = (
            len(REPORTING_MONTHS)
            * len(INDICATORS)
        )

        partner_summary.append({
            "Partner": partner_name,
            "County": partner["county"],
            "Expected records": expected,
            "Received records": received,
            "Reporting rate (%)": round(
                received / expected * 100, 1
            ) if expected else 0
        })

    partner_df = pd.DataFrame(partner_summary)

    if not partner_df.empty:

        st.dataframe(
            partner_df,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Partner reporting completeness")

        chart_data = partner_df.set_index("Partner")[
            "Reporting rate (%)"
        ]

        st.bar_chart(
            chart_data,
            y_min=0,
            y_max=100
        )

    else:

        st.info(
            "No partner records match the selected filters."
        )

    st.divider()

    # ----------------------------------------------
    # ACHIEVEMENTS AGAINST TARGETS
    # ----------------------------------------------

    st.subheader("Achievements against targets")

    if not filtered_data.empty:

        performance = (
            filtered_data.groupby(
                "Partner",
                as_index=False
            )
            .agg({
                "Target": "sum",
                "Achievement": "sum"
            })
        )

        performance["Achievement (%)"] = (
            performance["Achievement"]
            / performance["Target"] * 100
        ).round(1)

        st.caption(
            f"Selected indicator: {selected_indicator}"
        )

        chart_performance = performance.set_index("Partner")[
            ["Target", "Achievement"]
        ]

        st.bar_chart(
            chart_performance
        )

        st.dataframe(
            performance,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No achievement records match the selected filters."
        )

    st.divider()

    # ----------------------------------------------
    # MONTHLY PERFORMANCE
    # ----------------------------------------------

    st.subheader("Monthly achievement trend")

    if not filtered_data.empty:

        monthly_performance = (
            filtered_data.groupby(
                "Reporting Month",
                as_index=False
            )
            .agg({
                "Target": "sum",
                "Achievement": "sum"
            })
        )

        month_order = {
            month: index
            for index, month in enumerate(REPORTING_MONTHS)
        }

        monthly_performance["_order"] = (
            monthly_performance["Reporting Month"].map(month_order)
        )

        monthly_performance = (
            monthly_performance
            .sort_values("_order")
            .drop(columns="_order")
        )

        monthly_chart = monthly_performance.set_index(
            "Reporting Month"
        )[["Target", "Achievement"]]

        st.line_chart(
            monthly_chart
        )

        st.dataframe(
            monthly_performance,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No monthly performance data is available for these filters."
        )

    st.divider()

    # ----------------------------------------------
    # OUTSTANDING REPORTING GAPS
    # ----------------------------------------------

    st.subheader("Outstanding reporting gaps")

    gaps = []

    for partner in PARTNERS:

        partner_name = partner["name"]
        county = partner["county"]

        if partner_name not in selected_partners:
            continue

        if county not in selected_counties:
            continue

        partner_data = raw_data[
            raw_data["Partner"] == partner_name
        ]

        for month in REPORTING_MONTHS:

            for indicator in INDICATORS:

                if indicator != selected_indicator:
                    continue

                submitted = partner_data[
                    (partner_data["Reporting Month"] == month)
                    & (partner_data["Indicator"] == indicator)
                ]

                if submitted.empty:

                    gaps.append({
                        "Partner": partner_name,
                        "County": county,
                        "Reporting month": month,
                        "Missing indicator": indicator,
                        "Follow-up": "Request missing figures"
                    })

    if gaps:

        gaps_df = pd.DataFrame(gaps)

        st.warning(
            f"{len(gaps_df)} indicator submissions are outstanding "
            "for the selected filters."
        )

        st.dataframe(
            gaps_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success(
            "No outstanding submissions for the selected filters."
        )
