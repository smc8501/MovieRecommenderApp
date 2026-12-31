"""
Tests to test the ingestion of data from the TMDB API
"""
import io
import requests
import pytest
import ingest_movies

def unauthorised(*args, **kwargs):
    """Test function to check if TMDB API Key is valid"""
    response = requests.Response()
    response.status_code = 401
    response.raw = io.BytesIO(b'{"status_message": "Invalid API key"}')
    return response

@pytest.mark.parametrize("call", [
    lambda: ingest_movies.get_popular_movies("https://example.test", {}, 1)
])
def test_http_errors_are_raised(monkeypatch, call):
    """Test function to check that all the http error are raised"""
    monkeypatch.setattr(ingest_movies.requests, "get", unauthorised)
    with pytest.raises(requests.exceptions.HTTPError):
        call()

def test_failed_request_keeps_old_file(tmp_path, monkeypatch):
    """Test function to check when TMDB API rejects a request, your saved data is left untauched."""
    old_file = tmp_path / "popular_movies-1.json"
    old_file.write_text("good data")
    monkeypatch.setattr(ingest_movies, "RAW_DIR", tmp_path)
    monkeypatch.setattr(ingest_movies.requests, "get", unauthorised)

    ingest_movies.main()

    assert old_file.read_text() == "good data"
    assert list(tmp_path.iterdir()) == [old_file]
