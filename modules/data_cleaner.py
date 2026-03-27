"""
Universal Analytics AI - Data Cleaner Module
Auto-detect data quality issues and provide cleaning functionality.
"""

import pandas as pd
import numpy as np


def generate_cleaning_report(df: pd.DataFrame) -> dict:
    """
    Analyze a DataFrame for data quality issues.

    Returns:
        dict with 'issues' list and 'summary' text
    """
    issues = []
    total_cells = df.shape[0] * df.shape[1]

    # --- Missing values ---
    missing = df.isnull().sum()
    missing_cols = missing[missing > 0]
    if len(missing_cols) > 0:
        for col in missing_cols.index:
            count = missing_cols[col]
            pct = (count / len(df)) * 100
            issues.append({
                "type": "missing",
                "severity": "high" if pct > 30 else "medium" if pct > 10 else "low",
                "column": col,
                "detail": f"{count} missing values ({pct:.1f}%)",
            })

    # --- Duplicate rows ---
    dup_count = df.duplicated().sum()
    if dup_count > 0:
        pct = (dup_count / len(df)) * 100
        issues.append({
            "type": "duplicates",
            "severity": "high" if pct > 20 else "medium",
            "column": "ALL",
            "detail": f"{dup_count} duplicate rows ({pct:.1f}%)",
        })

    # --- Outliers (IQR method) ---
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        iqr = q3 - q1
        if iqr == 0:
            continue
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outlier_count = ((df[col] < lower) | (df[col] > upper)).sum()
        if outlier_count > 0:
            pct = (outlier_count / len(df)) * 100
            issues.append({
                "type": "outlier",
                "severity": "medium" if pct > 5 else "low",
                "column": col,
                "detail": f"{outlier_count} outliers ({pct:.1f}%) outside [{lower:.2f}, {upper:.2f}]",
            })

    # --- Constant columns (only 1 unique value) ---
    for col in df.columns:
        if df[col].nunique() <= 1:
            issues.append({
                "type": "constant",
                "severity": "low",
                "column": col,
                "detail": f"Column has only {df[col].nunique()} unique value(s) — may be useless",
            })

    # --- High cardinality strings (possible ID columns) ---
    string_cols = df.select_dtypes(include=["object"]).columns
    for col in string_cols:
        unique_ratio = df[col].nunique() / len(df) if len(df) > 0 else 0
        if unique_ratio > 0.9 and len(df) > 10:
            issues.append({
                "type": "high_cardinality",
                "severity": "low",
                "column": col,
                "detail": f"{df[col].nunique()} unique values ({unique_ratio:.0%}) — likely an ID column",
            })

    # Summary
    total_missing = df.isnull().sum().sum()
    missing_pct = (total_missing / total_cells * 100) if total_cells > 0 else 0

    summary = (
        f"📊 Data Quality Report: {len(df)} rows × {len(df.columns)} columns\n"
        f"   Missing: {total_missing} cells ({missing_pct:.1f}%)\n"
        f"   Duplicates: {dup_count} rows\n"
        f"   Issues found: {len(issues)}"
    )

    return {
        "issues": issues,
        "summary": summary,
        "total_issues": len(issues),
        "missing_total": int(total_missing),
        "duplicate_total": int(dup_count),
    }


def auto_clean(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """
    Automatically clean a DataFrame.

    Returns:
        tuple of (cleaned DataFrame, list of changes made)
    """
    changes = []
    cleaned = df.copy()
    original_rows = len(cleaned)

    # 1. Remove duplicate rows
    dup_count = cleaned.duplicated().sum()
    if dup_count > 0:
        cleaned = cleaned.drop_duplicates()
        changes.append(f"🗑️ Removed {dup_count} duplicate rows")

    # 2. Remove constant columns
    for col in cleaned.columns:
        if cleaned[col].nunique() <= 1 and len(cleaned) > 1:
            cleaned = cleaned.drop(columns=[col])
            changes.append(f"🗑️ Dropped constant column: {col}")

    # 3. Fill missing numeric values with median
    numeric_cols = cleaned.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        missing = cleaned[col].isnull().sum()
        if missing > 0:
            median_val = cleaned[col].median()
            cleaned[col] = cleaned[col].fillna(median_val)
            changes.append(f"🔧 Filled {missing} missing values in '{col}' with median ({median_val:.2f})")

    # 4. Fill missing string values with "Unknown"
    string_cols = cleaned.select_dtypes(include=["object"]).columns
    for col in string_cols:
        missing = cleaned[col].isnull().sum()
        if missing > 0:
            cleaned[col] = cleaned[col].fillna("Unknown")
            changes.append(f"🔧 Filled {missing} missing values in '{col}' with 'Unknown'")

    # 5. Strip whitespace from string columns
    for col in string_cols:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].astype(str).str.strip()

    if not changes:
        changes.append("✅ Data is already clean — no changes needed")

    changes.append(f"📊 Result: {len(cleaned)} rows × {len(cleaned.columns)} columns (was {original_rows} × {len(df.columns)})")

    return cleaned, changes
