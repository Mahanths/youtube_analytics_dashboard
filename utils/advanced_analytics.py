import pandas as pd
import numpy as np

# -------------------------------------------------
# 1. OUTLIER DETECTION
# -------------------------------------------------
def detect_outliers(df: pd.DataFrame):
    mean_views = df["views"].mean()
    std_views = df["views"].std()

    mean_eng = df["engagement_score"].mean()
    std_eng = df["engagement_score"].std()

    viral = df[df["views"] > mean_views + 2 * std_views]
    weak = df[df["engagement_score"] < mean_eng - std_eng]

    return viral, weak


# -------------------------------------------------
# 2. CHANNEL HEALTH SCORE (0–100)
# -------------------------------------------------
def channel_health_score(df: pd.DataFrame):
    engagement_score = min(df["engagement_score"].mean() * 1000, 100)
    consistency_score = min(len(df) * 2, 100)
    views_score = min(df["views"].mean() / 1_000_000 * 10, 100)

    final_score = round(
        (0.4 * engagement_score) +
        (0.3 * consistency_score) +
        (0.3 * views_score),
        2
    )

    return min(final_score, 100)


# -------------------------------------------------
# 3. ENGAGEMENT PREDICTION
# -------------------------------------------------
def predict_next_engagement(df: pd.DataFrame):
    recent = df.sort_values("published_at").tail(5)
    return round(recent["engagement_score"].mean(), 4)


# -------------------------------------------------
# 4. CONTENT TYPE ANALYSIS (TITLE-BASED)
# -------------------------------------------------
def classify_content(title: str):
    title = title.lower()

    if any(k in title for k in ["challenge", "vs", "last to"]):
        return "Challenge"
    if any(k in title for k in ["giveaway", "win", "$"]):
        return "Giveaway"
    if any(k in title for k in ["experiment", "testing", "science"]):
        return "Experiment"
    if any(k in title for k in ["survive", "24 hours", "days"]):
        return "Endurance"
    return "General"


def add_content_type(df: pd.DataFrame):
    df = df.copy()
    df["content_type"] = df["title"].apply(classify_content)
    return df


# -------------------------------------------------
# 5. AUDIENCE GROWTH ESTIMATION
# -------------------------------------------------
def estimate_audience_growth(df: pd.DataFrame):
    avg_eng = df["engagement_score"].mean()

    if avg_eng > 0.06:
        return "📈 High Growth Potential"
    elif avg_eng > 0.03:
        return "📊 Moderate Growth Potential"
    else:
        return "📉 Low Growth Potential"


# -------------------------------------------------
# 6. EXPLAINABILITY PANEL
# -------------------------------------------------
def generate_explanations(df: pd.DataFrame):
    explanations = []

    if df["likes"].mean() / df["views"].mean() > 0.05:
        explanations.append("High like-to-view ratio boosts engagement.")

    if df["comments"].mean() > 5000:
        explanations.append("Strong comment activity improves reach.")

    if len(df) > 40:
        explanations.append("Consistent uploads increase visibility.")

    if not explanations:
        explanations.append("Engagement depends mainly on view volume.")

    return explanations
