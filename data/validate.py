
import pandas as pd

from data.reporting_schedule import (
    REPORTING_SCHEDULE,
    SUBMISSION_DATES,
)

EXPECTED_MONTHS = list(REPORTING_SCHEDULE.keys())

EXPECTED_INDICATORS = [
    "Households receiving cash assistance",
    "People with access to safe water",
    "Hygiene kits distributed",
    "Community awareness sessions conducted",
]


def validate_reports(df):

    issues = []

    # Duplicate records
    duplicates = df[
        df.duplicated(
            subset=["Partner", "Reporting Month", "Indicator"],
            keep=False
        )
    ]

    for _, row in duplicates.iterrows():
        issues.append({
            "Partner": row["Partner"],
            "County": row["County"],
            "Reporting Month": row["Reporting Month"],
            "Indicator": row["Indicator"],
            "Issue": "Duplicate record",
            "Severity": "High",
            "Action": "Flagged for review; no record deleted.",
        })

    # Missing values
    required_columns = [
        "Partner", "County", "Reporting Month",
        "Indicator", "Target", "Achievement"
    ]

    for _, row in df.iterrows():
        missing = [
            col for col in required_columns
            if pd.isna(row[col]) or row[col] == ""
        ]

        if missing:
            issues.append({
                "Partner": row.get("Partner", "Unknown"),
                "County": row.get("County", "Unknown"),
                "Reporting Month": row.get("Reporting Month", "Unknown"),
                "Indicator": row.get("Indicator", "Unknown"),
                "Issue": "Missing values: " + ", ".join(missing),
                "Severity": "High",
                "Action": "Referred to partner for clarification.",
            })

    # Negative achievements
    for _, row in df[df["Achievement"] < 0].iterrows():
        issues.append({
            "Partner": row["Partner"],
            "County": row["County"],
            "Reporting Month": row["Reporting Month"],
            "Indicator": row["Indicator"],
            "Issue": "Negative achievement",
            "Severity": "High",
            "Action": "Rejected pending partner verification.",
        })

    # Unusually high achievements
    for _, row in df.iterrows():
        if row["Achievement"] > row["Target"] * 1.5:
            issues.append({
                "Partner": row["Partner"],
                "County": row["County"],
                "Reporting Month": row["Reporting Month"],
                "Indicator": row["Indicator"],
                "Issue": "Achievement exceeds 150% of target",
                "Severity": "Medium",
                "Action": "Flagged for verification with partner.",
            })

    # Missing indicators within submitted reports
    partners = df["Partner"].dropna().unique()

    for partner in partners:
        partner_data = df[df["Partner"] == partner]

        for month in EXPECTED_MONTHS:
            for indicator in EXPECTED_INDICATORS:
                exists = partner_data[
                    (partner_data["Reporting Month"] == month) &
                    (partner_data["Indicator"] == indicator)
                ]

                if exists.empty:
                    issues.append({
                        "Partner": partner,
                        "County": "",
                        "Reporting Month": month,
                        "Indicator": indicator,
                        "Issue": "Missing indicator submission",
                        "Severity": "High",
                        "Action": "Follow up with partner for missing figures.",
                    })

    # Late and missing monthly reports
    for partner, submissions in SUBMISSION_DATES.items():

        for month, deadline in REPORTING_SCHEDULE.items():

            submitted = submissions.get(month)

            if submitted is None:
                issue = "Monthly report not received"
                severity = "High"
                action = "Contact partner and request submission."

            elif pd.to_datetime(submitted) > pd.to_datetime(deadline):
                issue = "Late monthly report"
                severity = "Medium"
                action = "Record delay and follow up with partner."

            else:
                continue

            issues.append({
                "Partner": partner,
                "County": "",
                "Reporting Month": month,
                "Indicator": "All indicators",
                "Issue": issue,
                "Severity": severity,
                "Action": action,
            })

    return pd.DataFrame(issues)
