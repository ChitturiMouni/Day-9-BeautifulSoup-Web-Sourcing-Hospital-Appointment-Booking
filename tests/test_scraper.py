from pathlib import Path
import pytest
import requests
from scraper import (
    extract_html_tables, validate_url, fetch_tables, save_tables,
    ScrapeError
)

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "data" / "sample_opd_page.html").read_text(encoding="utf-8")

def test_extracts_structural_table_and_headers():
    tables = extract_html_tables(HTML, "https://example.gov/hospital/opd")
    assert len(tables) == 1
    assert list(tables[0].columns) == ["source_url", "Department", "OPD Days", "Timings"]
    assert len(tables[0]) == 2

def test_extracts_table_with_bold_td_header_row():
    html = """
    <table>
      <tr><td><b>Department</b></td><td><strong>OPD Days</strong></td></tr>
      <tr><td>Medicine</td><td>Daily</td></tr>
    </table>
    """
    tables = extract_html_tables(html, "https://example.gov/hospital/opd")
    assert len(tables) == 1
    assert list(tables[0].columns) == ["source_url", "Department", "OPD Days"]
    assert tables[0].iloc[0].tolist() == [
        "https://example.gov/hospital/opd", "Medicine", "Daily"
    ]

def test_empty_html_rejected():
    with pytest.raises(ValueError):
        extract_html_tables(" ")

@pytest.mark.parametrize("url", [
    "http://example.gov/table",
    "https://not-allowed.example/table",
    "",
    "https:///missing-host"
])
def test_url_validation(url):
    with pytest.raises(ValueError):
        validate_url(url, ["example.gov"])

def test_rejects_out_of_range_timeout():
    class NeverUsed: pass
    with pytest.raises(ValueError):
        fetch_tables("https://example.gov/table", ["example.gov"], timeout_seconds=0)

def test_fetch_and_save_using_mock_session(tmp_path):
    class Response:
        status_code = 200
        text = HTML
        def raise_for_status(self): pass
    class Session:
        def get(self, *args, **kwargs): return Response()
    result = fetch_tables("https://example.gov/opd", ["example.gov"], session=Session())
    assert result.status_code == 200
    paths = save_tables(result, tmp_path)
    assert len(paths) == 1
    assert paths[0].exists()

def test_http_failure_becomes_scrape_error():
    class Session:
        def get(self, *args, **kwargs):
            raise requests.Timeout("timed out")
    with pytest.raises(ScrapeError):
        fetch_tables("https://example.gov/opd", ["example.gov"], session=Session())

def test_no_semantic_tables_is_error():
    class Response:
        status_code = 200
        text = "<html><body><p>No tables</p></body></html>"
        def raise_for_status(self): pass
    class Session:
        def get(self, *args, **kwargs): return Response()
    with pytest.raises(ScrapeError):
        fetch_tables("https://example.gov/opd", ["example.gov"], session=Session())
