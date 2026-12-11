"""Polite public-page table extraction for hospital OPD information."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable
from urllib.parse import urlparse
import time
import requests
import pandas as pd
from bs4 import BeautifulSoup

class ScrapeError(RuntimeError):
    """Raised when a public page cannot be safely fetched or parsed."""

@dataclass
class ScrapeResult:
    url: str
    tables: list[pd.DataFrame]
    elapsed_seconds: float
    status_code: int

def validate_url(url: str, allowed_domains: Iterable[str]) -> None:
    if not isinstance(url, str) or not url.strip():
        raise ValueError("URL is required.")
    parsed = urlparse(url)
    if parsed.scheme != "https":
        raise ValueError("Only HTTPS public pages are allowed.")
    if not parsed.hostname:
        raise ValueError("URL must include a hostname.")
    allowed = {d.lower().strip() for d in allowed_domains}
    host = parsed.hostname.lower()
    if not any(host == d or host.endswith("." + d) for d in allowed):
        raise ValueError(f"Host '{host}' is not in the configured allow-list.")

def extract_html_tables(html: str, page_url: str = "fixture://local") -> list[pd.DataFrame]:
    """Extract tables with semantic or bold first-row headers."""
    if not isinstance(html, str) or not html.strip():
        raise ValueError("HTML content must not be empty.")
    soup = BeautifulSoup(html, "html.parser")
    frames = []
    for table in soup.find_all("table"):
        rows = table.find_all("tr")
        if len(rows) < 2:
            continue
        header_row = next(
            (row for row in rows if row.find("th", recursive=False)), None
        )
        if header_row is not None:
            header_cells = header_row.find_all("th", recursive=False)
        else:
            header_row = rows[0]
            header_cells = header_row.find_all("td", recursive=False)
            if not header_cells or not all(
                cell.find(["b", "strong"]) for cell in header_cells
            ):
                continue
        if not header_cells:
            continue
        header_names = [cell.get_text(" ", strip=True) or f"column_{i+1}"
                        for i, cell in enumerate(header_cells)]
        body_rows = []
        for tr in rows:
            if tr is header_row or tr.find("th"):
                continue
            cells = tr.find_all(["td", "th"], recursive=False)
            if not cells:
                continue
            values = [c.get_text(" ", strip=True) for c in cells]
            if len(values) == len(header_names):
                body_rows.append(values)
        if body_rows:
            frame = pd.DataFrame(body_rows, columns=header_names)
            frame.insert(0, "source_url", page_url)
            frames.append(frame)
    return frames

def fetch_tables(url: str, allowed_domains: Iterable[str], timeout_seconds: int = 15,
                 min_interval_seconds: float = 1.0, session=None) -> ScrapeResult:
    """Fetch one allow-listed HTTPS page and extract its structural tables."""
    validate_url(url, allowed_domains)
    if timeout_seconds < 1 or timeout_seconds > 60:
        raise ValueError("timeout_seconds must be between 1 and 60.")
    if min_interval_seconds < 0:
        raise ValueError("min_interval_seconds cannot be negative.")
    client = session or requests.Session()
    headers = {"User-Agent": "EducationalHospitalTableResearch/1.0 (polite public-page parser)"}
    started = time.perf_counter()
    try:
        response = client.get(url, headers=headers, timeout=timeout_seconds)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise ScrapeError(f"Could not retrieve public page: {exc}") from exc
    elapsed = time.perf_counter() - started
    tables = extract_html_tables(response.text, url)
    if not tables:
        raise ScrapeError("No semantic HTML tables with header rows were found.")
    return ScrapeResult(url=url, tables=tables, elapsed_seconds=elapsed,
                        status_code=response.status_code)

def save_tables(result: ScrapeResult, output_dir: str | Path) -> list[Path]:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    saved = []
    for index, frame in enumerate(result.tables, start=1):
        path = output / f"table_{index}.csv"
        frame.to_csv(path, index=False)
        saved.append(path)
    return saved
