"""
Universal Analytics AI - API Connector Module
Fetch data from external URLs: CSV, JSON APIs, and Google Sheets.
"""

import pandas as pd
import requests
import re
import io


def fetch_from_url(url: str, source_type: str = "csv") -> tuple[pd.DataFrame, str]:
    """
    Fetch data from a URL and return as DataFrame.

    Args:
        url: The URL to fetch data from
        source_type: 'csv', 'json', or 'google_sheets'

    Returns:
        tuple of (DataFrame, status message)
    """
    if source_type == "google_sheets":
        return _fetch_google_sheet(url)
    elif source_type == "json":
        return _fetch_json(url)
    else:
        return _fetch_csv(url)


def _fetch_csv(url: str) -> tuple[pd.DataFrame, str]:
    """Fetch CSV data from a URL."""
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        df = pd.read_csv(io.StringIO(response.text))
        return df, f"✅ Loaded {len(df)} rows × {len(df.columns)} columns from CSV"
    except requests.RequestException as e:
        raise ConnectionError(f"Failed to fetch CSV: {str(e)}")
    except pd.errors.ParserError as e:
        raise ValueError(f"Failed to parse CSV: {str(e)}")


def _fetch_json(url: str) -> tuple[pd.DataFrame, str]:
    """Fetch JSON data from a URL and normalize into a DataFrame."""
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        data = response.json()

        # Handle common JSON structures
        if isinstance(data, list):
            df = pd.json_normalize(data)
        elif isinstance(data, dict):
            # Try common data keys
            for key in ["data", "results", "records", "items", "rows", "values"]:
                if key in data and isinstance(data[key], list):
                    df = pd.json_normalize(data[key])
                    return df, f"✅ Loaded {len(df)} rows × {len(df.columns)} columns from JSON (key: '{key}')"
            # Fallback: normalize the root object
            df = pd.json_normalize(data)
        else:
            raise ValueError("Unexpected JSON format")

        return df, f"✅ Loaded {len(df)} rows × {len(df.columns)} columns from JSON"
    except requests.RequestException as e:
        raise ConnectionError(f"Failed to fetch JSON: {str(e)}")


def _fetch_google_sheet(url: str) -> tuple[pd.DataFrame, str]:
    """
    Fetch data from a public Google Sheets URL.
    Converts share URL to CSV export URL automatically.
    """
    csv_url = _convert_gsheet_url(url)

    try:
        response = requests.get(csv_url, timeout=30)
        response.raise_for_status()
        df = pd.read_csv(io.StringIO(response.text))
        return df, f"✅ Loaded {len(df)} rows × {len(df.columns)} columns from Google Sheets"
    except requests.RequestException as e:
        raise ConnectionError(f"Failed to fetch Google Sheet: {str(e)}. Make sure the sheet is publicly shared.")


def _convert_gsheet_url(url: str) -> str:
    """Convert a Google Sheets share URL to CSV export URL."""
    # Pattern: https://docs.google.com/spreadsheets/d/{SHEET_ID}/...
    match = re.search(r"/spreadsheets/d/([a-zA-Z0-9_-]+)", url)
    if match:
        sheet_id = match.group(1)
        # Extract gid if present
        gid_match = re.search(r"gid=(\d+)", url)
        gid = gid_match.group(1) if gid_match else "0"
        return f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}"

    # If already a CSV export URL or unknown format, return as-is
    return url
