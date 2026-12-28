from fastapi.testclient import TestClient

from app import main


def test_model_lifecycle(monkeypatch, tmp_path):
    path = tmp_path / "iris.pkl"
    monkeypatch.setattr(main, "MODEL_PATH", str(path))
    monkeypatch.setattr(main.model_info, "MODEL_PATH", str(path))
    with TestClient(main.app) as client:
        assert path.is_file()
        assert client.get("/health").status_code == 200
        assert client.get("/ready").status_code == 200
        info = client.get("/model/info").json()
        assert info["status"] == "available"
        assert info["model_loaded_in_memory"] is True
        assert client.get("/model/version").status_code == 200
    assert main.app.state.model is None
