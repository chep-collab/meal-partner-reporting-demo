
import pandas as pd


def add_demo_issues(df):
    """Introduce fictional data-quality problems for demonstration."""

    sample = df.copy()

    # 1. Duplicate a submitted record
    duplicate = sample.iloc[[0]].copy()
    sample = pd.concat([sample, duplicate], ignore_index=True)

    # 2. Missing achievement
    sample.loc[1, "Achievement"] = None

    # 3. Negative achievement
    sample.loc[2, "Achievement"] = -25

    # 4. Unusually high achievement
    sample.loc[3, "Achievement"] = 1500

    return sample
