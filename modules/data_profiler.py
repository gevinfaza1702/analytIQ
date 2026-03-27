"""
Universal Analytics AI - Data Profiler Module
Auto-generates comprehensive data profiles from pandas DataFrames.
Produces statistics, patterns, and summaries for LLM agent consumption.
"""

import pandas as pd
import numpy as np


def profile_dataframe(df: pd.DataFrame) -> dict:
    """
    Generate a comprehensive data profile for a DataFrame.

    Returns:
        dict with overview, column details, quality metrics, and correlations
    """
    profile = {
        "overview": _get_overview(df),
        "columns": _get_column_profiles(df),
        "quality": _get_quality_metrics(df),
        "correlations": _get_correlations(df),
    }
    return profile


def profile_to_text(profile: dict) -> str:
    """Convert a profile dict to a formatted text summary for LLM consumption."""
    lines = []
    ov = profile["overview"]

    # Overview
    lines.append("=" * 60)
    lines.append("DATA PROFILE SUMMARY")
    lines.append("=" * 60)
    lines.append(f"Total Rows: {ov['total_rows']}")
    lines.append(f"Total Columns: {ov['total_columns']}")
    lines.append(f"Numeric Columns: {ov['numeric_columns']}")
    lines.append(f"Categorical Columns: {ov['categorical_columns']}")
    lines.append(f"DateTime Columns: {ov['datetime_columns']}")
    lines.append(f"Memory Usage: {ov['memory_usage_mb']:.2f} MB")
    lines.append(f"Duplicate Rows: {ov['duplicate_rows']}")
    lines.append(f"Missing Cells: {ov['missing_cells']} ({ov['missing_percentage']:.1f}%)")

    # Column Details
    lines.append("\n" + "-" * 60)
    lines.append("COLUMN DETAILS")
    lines.append("-" * 60)

    for col_info in profile["columns"]:
        lines.append(f"\n📊 {col_info['name']} ({col_info['dtype']})")
        lines.append(f"   Type: {col_info['category']}")
        lines.append(f"   Unique values: {col_info['unique_count']}")
        lines.append(f"   Missing: {col_info['missing_count']} ({col_info['missing_pct']:.1f}%)")

        if col_info["category"] == "numeric":
            stats = col_info["stats"]
            _fmt = lambda v: f"{v:.4g}" if v is not None else "N/A"
            lines.append(f"   Min: {_fmt(stats['min'])} | Max: {_fmt(stats['max'])}")
            lines.append(f"   Mean: {_fmt(stats['mean'])} | Median: {_fmt(stats['median'])}")
            lines.append(f"   Std Dev: {_fmt(stats['std'])}")
            if stats.get("skewness") is not None:
                lines.append(f"   Skewness: {stats['skewness']:.4g}")

        elif col_info["category"] == "categorical":
            top = col_info.get("top_values", [])
            if top:
                lines.append(f"   Top values: {', '.join(str(v) for v in top[:5])}")

    # Quality Metrics
    q = profile["quality"]
    lines.append("\n" + "-" * 60)
    lines.append("DATA QUALITY")
    lines.append("-" * 60)
    lines.append(f"Completeness Score: {q['completeness_score']:.1f}%")
    lines.append(f"Uniqueness Score: {q['uniqueness_score']:.1f}%")

    if q["high_missing_columns"]:
        lines.append(f"⚠️ High Missing (>30%): {', '.join(q['high_missing_columns'])}")

    if q["constant_columns"]:
        lines.append(f"⚠️ Constant Columns: {', '.join(q['constant_columns'])}")

    # Correlations
    if profile["correlations"]:
        lines.append("\n" + "-" * 60)
        lines.append("TOP CORRELATIONS")
        lines.append("-" * 60)
        for corr in profile["correlations"][:10]:
            lines.append(f"   {corr['col1']} ↔ {corr['col2']}: {corr['correlation']:.3f}")

    return "\n".join(lines)


def _get_overview(df: pd.DataFrame) -> dict:
    """Get high-level overview stats."""
    total_cells = df.shape[0] * df.shape[1]
    missing_cells = df.isnull().sum().sum()

    return {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "numeric_columns": len(df.select_dtypes(include=[np.number]).columns),
        "categorical_columns": len(df.select_dtypes(include=["object", "category"]).columns),
        "datetime_columns": len(df.select_dtypes(include=["datetime64"]).columns),
        "memory_usage_mb": df.memory_usage(deep=True).sum() / (1024 * 1024),
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_cells": int(missing_cells),
        "missing_percentage": (missing_cells / total_cells * 100) if total_cells > 0 else 0,
    }


def _get_column_profiles(df: pd.DataFrame) -> list[dict]:
    """Get detailed profile for each column."""
    profiles = []

    for col in df.columns:
        col_data = df[col]
        col_info = {
            "name": col,
            "dtype": str(col_data.dtype),
            "unique_count": int(col_data.nunique()),
            "missing_count": int(col_data.isnull().sum()),
            "missing_pct": col_data.isnull().sum() / len(df) * 100 if len(df) > 0 else 0,
        }

        if pd.api.types.is_numeric_dtype(col_data):
            col_info["category"] = "numeric"
            col_info["stats"] = {
                "min": float(col_data.min()) if not col_data.isnull().all() else None,
                "max": float(col_data.max()) if not col_data.isnull().all() else None,
                "mean": float(col_data.mean()) if not col_data.isnull().all() else None,
                "median": float(col_data.median()) if not col_data.isnull().all() else None,
                "std": float(col_data.std()) if not col_data.isnull().all() else None,
                "skewness": float(col_data.skew()) if not col_data.isnull().all() and len(col_data.dropna()) > 2 else None,
            }
        elif pd.api.types.is_datetime64_any_dtype(col_data):
            col_info["category"] = "datetime"
            col_info["stats"] = {
                "min": str(col_data.min()),
                "max": str(col_data.max()),
            }
        else:
            col_info["category"] = "categorical"
            top_values = col_data.value_counts().head(10).index.tolist()
            col_info["top_values"] = top_values
            col_info["stats"] = {}

        profiles.append(col_info)

    return profiles


def _get_quality_metrics(df: pd.DataFrame) -> dict:
    """Calculate data quality metrics."""
    total_cells = df.shape[0] * df.shape[1]
    missing_cells = df.isnull().sum().sum()

    completeness = ((total_cells - missing_cells) / total_cells * 100) if total_cells > 0 else 100
    uniqueness = (df.drop_duplicates().shape[0] / df.shape[0] * 100) if df.shape[0] > 0 else 100

    # Columns with >30% missing
    missing_pct = df.isnull().sum() / len(df) * 100
    high_missing = missing_pct[missing_pct > 30].index.tolist()

    # Constant columns
    constant_cols = [col for col in df.columns if df[col].nunique() <= 1]

    return {
        "completeness_score": completeness,
        "uniqueness_score": uniqueness,
        "high_missing_columns": high_missing,
        "constant_columns": constant_cols,
    }


def _get_correlations(df: pd.DataFrame) -> list[dict]:
    """Get top correlations between numeric columns."""
    numeric_df = df.select_dtypes(include=[np.number])

    if numeric_df.shape[1] < 2:
        return []

    corr_matrix = numeric_df.corr()
    correlations = []

    for i in range(len(corr_matrix.columns)):
        for j in range(i + 1, len(corr_matrix.columns)):
            col1 = corr_matrix.columns[i]
            col2 = corr_matrix.columns[j]
            corr_val = corr_matrix.iloc[i, j]

            if not np.isnan(corr_val) and abs(corr_val) > 0.3:
                correlations.append({
                    "col1": col1,
                    "col2": col2,
                    "correlation": round(corr_val, 4),
                })

    # Sort by absolute correlation value
    correlations.sort(key=lambda x: abs(x["correlation"]), reverse=True)
    return correlations
