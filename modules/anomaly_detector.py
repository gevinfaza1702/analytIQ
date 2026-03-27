"""
Universal Analytics AI - Anomaly Detection Module
Auto-detect anomalies in numeric data using statistical methods.
"""

import pandas as pd
import numpy as np


def detect_anomalies(df: pd.DataFrame, method: str = "iqr", sensitivity: float = 1.5) -> dict:
    """
    Detect anomalies in all numeric columns of a DataFrame.

    Args:
        df: Input DataFrame
        method: 'iqr' (Interquartile Range) or 'zscore' (Z-Score)
        sensitivity: IQR multiplier (default 1.5) or Z-Score threshold (default 3.0)

    Returns:
        dict with anomaly details per column and overall summary
    """
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    results = {"columns": {}, "total_anomalies": 0, "total_cells": 0}

    for col in numeric_cols:
        series = df[col].dropna()
        if len(series) < 5:
            continue

        if method == "iqr":
            anomaly_mask = _iqr_detect(series, sensitivity)
        else:
            anomaly_mask = _zscore_detect(series, sensitivity)

        anomaly_indices = series[anomaly_mask].index.tolist()
        anomaly_values = series[anomaly_mask].tolist()

        if len(anomaly_indices) > 0:
            results["columns"][col] = {
                "count": len(anomaly_indices),
                "percentage": len(anomaly_indices) / len(series) * 100,
                "indices": anomaly_indices[:20],  # Limit to 20
                "values": anomaly_values[:20],
                "min_anomaly": float(min(anomaly_values)),
                "max_anomaly": float(max(anomaly_values)),
                "normal_range": {
                    "min": float(series[~anomaly_mask].min()) if (~anomaly_mask).any() else None,
                    "max": float(series[~anomaly_mask].max()) if (~anomaly_mask).any() else None,
                },
                "stats": {
                    "mean": float(series.mean()),
                    "std": float(series.std()),
                    "median": float(series.median()),
                },
            }
            results["total_anomalies"] += len(anomaly_indices)

        results["total_cells"] += len(series)

    return results


def _iqr_detect(series: pd.Series, multiplier: float = 1.5) -> pd.Series:
    """Detect anomalies using IQR method."""
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    lower = q1 - multiplier * iqr
    upper = q3 + multiplier * iqr
    return (series < lower) | (series > upper)


def _zscore_detect(series: pd.Series, threshold: float = 3.0) -> pd.Series:
    """Detect anomalies using Z-Score method."""
    mean = series.mean()
    std = series.std()
    if std == 0:
        return pd.Series(False, index=series.index)
    z_scores = np.abs((series - mean) / std)
    return z_scores > threshold
