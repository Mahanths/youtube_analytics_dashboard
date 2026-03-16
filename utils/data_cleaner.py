import pandas as pd

def clean_video_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans raw video dataframe:
    - Converts dates
    - Removes invalid rows
    - Ensures numeric columns
    """

    df = df.copy()

    # Convert published_at to datetime
    df["published_at"] = pd.to_datetime(
        df["published_at"],
        errors="coerce",
        utc=True
    ).dt.tz_localize(None)

    # Remove rows with missing critical data
    df.dropna(
        subset=["video_id", "title", "views"],
        inplace=True
    )

    # Ensure numeric columns
    numeric_cols = ["views", "likes", "comments"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    return df
