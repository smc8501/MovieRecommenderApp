""" 
Tests to check paths are working
"""
import json
from pathlib import Path
import ingest_movies
import database



ROOT = Path(__file__).resolve().parents[1]


def test_paths_point_to_repo():
    """A test to check each scripts directories """
    assert database.BASE_DIR == ROOT
    assert ingest_movies.RAW_DIR == ROOT/"data"/"raw"

def test_build_works_from_another_folder(tmp_path, monkeypatch, capsys):
    """A test to check that the database is created"""
    raw = tmp_path/"data"/"raw"
    raw.mkdir(parents=True)
    movies = {"page": 1, "results": [{"id": 1, "title": "A"}, {"id": 2, "title": "B"}]}
    (raw/"popular_movies-1.json").write_text(json.dumps(movies))
    elsewhere = tmp_path/"elsewhere"
    elsewhere.mkdir()


    monkeypatch.setattr(database, "BASE_DIR", tmp_path)
    monkeypatch.chdir(elsewhere)
    database.main([])

    assert (tmp_path/"database"/"moviesDB.duckdb").exists()
    assert capsys.readouterr().out.strip().endswith("2")
