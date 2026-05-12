import pandas as pd

def load_data(filepath: str) -> pd.DataFrame:
    ext = filepath.rsplit(".", 1)[-1].lower()
    if ext in ("xlsx", "xls"):
        df = pd.read_excel(filepath)
    else:
        df = pd.read_csv(filepath)

    df["Date"] = pd.to_datetime(df["Date"])
    df["Month"] = df["Date"].dt.to_period("M").astype(str)
    df["Profit"] = df["Revenue"] - df["Cost"]
    return df
