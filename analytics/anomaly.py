import pandas as pd


ANOMALY_THRESHOLDS = {
    "PM2.5": 35.0,
    "CO": 9.0,
    "NO2": 100.0,
}


def add_anomaly_flags(dataframe: pd.DataFrame) -> pd.DataFrame:
    if dataframe.empty:
        dataframe = dataframe.copy()
        dataframe["is_anomaly"] = False
        return dataframe

    frame = dataframe.copy()
    frame["is_anomaly"] = frame.apply(
        lambda row: row["value"] > ANOMALY_THRESHOLDS.get(row["pollutant"], float("inf")),
        axis=1,
    )
    return frame

