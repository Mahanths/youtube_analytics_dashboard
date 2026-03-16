import pandas as pd

def add_engagement_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Adds derived engagement metrics:
    - like_rate
    - comment_rate
    - engagement_score
    """

    df = df.copy()

    # Avoid division by zero
    df = df[df["views"] > 0]

    df["like_rate"] = df["likes"] / df["views"]
    df["comment_rate"] = df["comments"] / df["views"]
    df["engagement_score"] = (
        df["likes"] + df["comments"]
    ) / df["views"]

    return df
