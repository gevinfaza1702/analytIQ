"""
Universal Analytics AI - Data Comparator
Compares two DataFrames and generates a text summary of differences.
"""

import pandas as pd
import numpy as np


def compare_dataframes(df1: pd.DataFrame, df2: pd.DataFrame, name1: str = "File A", name2: str = "File B") -> str:
    """
    Compare two DataFrames and return a text report of differences.

    Args:
        df1: First DataFrame
        df2: Second DataFrame
        name1: Name label for first file
        name2: Name label for second file

    Returns:
        Text summary of differences between the two datasets.
    """
    report_lines = [
        f"=== DATA COMPARISON: {name1} vs {name2} ===\n",
    ]

    # --- Shape comparison ---
    report_lines.append(f"📐 Shape:")
    report_lines.append(f"  {name1}: {df1.shape[0]} rows × {df1.shape[1]} columns")
    report_lines.append(f"  {name2}: {df2.shape[0]} rows × {df2.shape[1]} columns")
    row_diff = df2.shape[0] - df1.shape[0]
    if row_diff != 0:
        direction = "more" if row_diff > 0 else "fewer"
        report_lines.append(f"  → {name2} has {abs(row_diff)} {direction} rows")

    # --- Column comparison ---
    cols1 = set(df1.columns)
    cols2 = set(df2.columns)
    common_cols = cols1 & cols2
    only_in_1 = cols1 - cols2
    only_in_2 = cols2 - cols1

    report_lines.append(f"\n📊 Columns:")
    report_lines.append(f"  Common columns: {len(common_cols)}")
    if only_in_1:
        report_lines.append(f"  Only in {name1}: {', '.join(sorted(only_in_1))}")
    if only_in_2:
        report_lines.append(f"  Only in {name2}: {', '.join(sorted(only_in_2))}")

    # --- Numeric column comparison ---
    numeric_common = [c for c in common_cols if pd.api.types.is_numeric_dtype(df1[c]) and pd.api.types.is_numeric_dtype(df2[c])]

    if numeric_common:
        report_lines.append(f"\n📈 Numeric Column Changes (common columns):")
        for col in sorted(numeric_common):
            mean1 = df1[col].mean()
            mean2 = df2[col].mean()
            if pd.notna(mean1) and pd.notna(mean2) and mean1 != 0:
                pct_change = ((mean2 - mean1) / abs(mean1)) * 100
                arrow = "🔺" if pct_change > 0 else "🔻" if pct_change < 0 else "➡️"
                report_lines.append(
                    f"  {col}:"
                    f" mean {mean1:.2f} → {mean2:.2f} ({arrow} {pct_change:+.1f}%)"
                    f" | sum {df1[col].sum():.0f} → {df2[col].sum():.0f}"
                )

    # --- Missing values ---
    report_lines.append(f"\n🕳️ Missing Values:")
    missing1 = df1[list(common_cols)].isnull().sum().sum() if common_cols else 0
    missing2 = df2[list(common_cols)].isnull().sum().sum() if common_cols else 0
    report_lines.append(f"  {name1}: {missing1} missing values (common columns)")
    report_lines.append(f"  {name2}: {missing2} missing values (common columns)")

    # --- Duplicate rows ---
    dup1 = df1.duplicated().sum()
    dup2 = df2.duplicated().sum()
    report_lines.append(f"\n🔄 Duplicates:")
    report_lines.append(f"  {name1}: {dup1} duplicate rows")
    report_lines.append(f"  {name2}: {dup2} duplicate rows")

    # --- Top changes summary ---
    if numeric_common:
        changes = []
        for col in numeric_common:
            mean1 = df1[col].mean()
            mean2 = df2[col].mean()
            if pd.notna(mean1) and pd.notna(mean2) and mean1 != 0:
                pct = abs(((mean2 - mean1) / abs(mean1)) * 100)
                changes.append((col, pct))

        changes.sort(key=lambda x: x[1], reverse=True)
        if changes:
            report_lines.append(f"\n🏆 Biggest Changes (by mean % change):")
            for col, pct in changes[:5]:
                report_lines.append(f"  {col}: {pct:.1f}% change")

    return "\n".join(report_lines)
