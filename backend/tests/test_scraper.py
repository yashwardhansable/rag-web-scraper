from unittest.mock import patch, Mock

import pytest
import requests

from scraper import scrape_url


def _mock_response(html: str, status_code: int = 200):
    """Create a mock requests.Response with the given HTML body."""
    resp = Mock(spec=requests.Response)
    resp.status_code = status_code
    resp.text = html
    resp.raise_for_status = Mock()
    if status_code >= 400:
        resp.raise_for_status.side_effect = requests.HTTPError(
            response=resp
        )
    return resp


@patch("scraper.requests.get")
def test_scrape_extracts_title(mock_get):
    html = "<html><head><title>My Page</title></head><body><p>Hello world</p></body></html>"
    mock_get.return_value = _mock_response(html)

    result = scrape_url("https://example.com")

    assert result["title"] == "My Page"
    assert "Hello world" in result["text"]
    assert result["url"] == "https://example.com"


@patch("scraper.requests.get")
def test_scrape_strips_scripts(mock_get):
    html = (
        "<html><body>"
        "<script>var x = 1;</script>"
        "<p>Visible text</p>"
        "<script>alert('hi')</script>"
        "</body></html>"
    )
    mock_get.return_value = _mock_response(html)

    result = scrape_url("https://example.com")

    assert "var x" not in result["text"]
    assert "alert" not in result["text"]
    assert "Visible text" in result["text"]


@patch("scraper.requests.get")
def test_scrape_strips_nav_footer(mock_get):
    html = (
        "<html><body>"
        "<nav><a href='/'>Home</a></nav>"
        "<p>Main content here</p>"
        "<footer>Copyright 2025</footer>"
        "</body></html>"
    )
    mock_get.return_value = _mock_response(html)

    result = scrape_url("https://example.com")

    assert "Home" not in result["text"]
    assert "Copyright" not in result["text"]
    assert "Main content here" in result["text"]


@patch("scraper.requests.get")
def test_scrape_raises_on_empty_page(mock_get):
    html = "<html><body><script>only scripts</script></body></html>"
    mock_get.return_value = _mock_response(html)

    with pytest.raises(ValueError, match="no text content"):
        scrape_url("https://example.com")


@patch("scraper.requests.get")
def test_scrape_raises_on_http_error(mock_get):
    mock_get.return_value = _mock_response("<html></html>", status_code=404)

    with pytest.raises(requests.HTTPError):
        scrape_url("https://example.com")
