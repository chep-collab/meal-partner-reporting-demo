
import pandas as pd
from pathlib import Path

REPORTS_DIR = Path(__file__).parent / "partner_reports"

STANDARD_COLUMNS = [
    "Partner",
    "County",
    "Sub-county",
    "Reporting Month",
    "Indicator",
    "Target",
    "Achievement",
]


# Illustrative monthly targets for this fictional programme
INDICATOR_TARGETS = {
    "Households receiving cash assistance": 400,
    "People with access to safe water": 1000,
    "Hygiene kits distributed": 400,
    "Community awareness sessions conducted": 15,
}


def standardise_garissa():

    df = pd.read_csv(
        REPORTS_DIR / "garissa_partner.csv"
    )

    return df[STANDARD_COLUMNS]


def standardise_kitui():

    df = pd.read_csv(
        REPORTS_DIR / "kitui_kobo.csv"
    )

    partner_names = {
        "KDN": "Kitui Development Network"
    }

    indicators = {
        "hh_cash_received": "Households receiving cash assistance",
        "people_safe_water": "People with access to safe water",
        "hygiene_kits": "Hygiene kits distributed",
        "community_sessions": "Community awareness sessions conducted",
    }

    df["Partner"] = df["partner_code"].map(partner_names)
    df["County"] = df["county_name"]
    df["Sub-county"] = df["sub_county"]
    df["Reporting Month"] = df["report_month"]

    records = []

    for _, row in df.iterrows():

        for column, indicator in indicators.items():

            records.append({
                "Partner": row["Partner"],
                "County": row["County"],
                "Sub-county": row["Sub-county"],
                "Reporting Month": row["Reporting Month"],
                "Indicator": indicator,
                "Target": INDICATOR_TARGETS[indicator],
                "Achievement": row[column],
            })

    return pd.DataFrame(records)


def standardise_turkana():

    df = pd.read_csv(
        REPORTS_DIR / "turkana_partner.csv",
        thousands=","
    )

    indicators = {
        "Cash Beneficiaries": "Households receiving cash assistance",
        "Safe Water Beneficiaries": "People with access to safe water",
        "Kit Distribution": "Hygiene kits distributed",
        "Meetings Held": "Community awareness sessions conducted",
    }

    records = []

    for _, row in df.iterrows():

        for column, indicator in indicators.items():

            records.append({
                "Partner": row["Implementing Organisation"],
                "County": row["Area"].replace(" Central", ""),
                "Sub-county": row["Area"],
                "Reporting Month": row["Period"],
                "Indicator": indicator,
                "Target": INDICATOR_TARGETS[indicator],
                "Achievement": row[column],
            })

    return pd.DataFrame(records)


def load_all_reports():

    garissa = standardise_garissa()
    kitui = standardise_kitui()
    turkana = standardise_turkana()

    combined = pd.concat(
        [garissa, kitui, turkana],
        ignore_index=True
    )

    combined["Target"] = pd.to_numeric(
        combined["Target"],
        errors="coerce"
    )

    combined["Achievement"] = pd.to_numeric(
        combined["Achievement"],
        errors="coerce"
    )

    return combined[STANDARD_COLUMNS]
