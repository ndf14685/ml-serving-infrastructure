from unittest.mock import Mock

from fastapi.testclient import TestClient

from app import main


def test_prediction_auth_and_readiness(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "MODEL_PATH", str(tmp_path / "missing.pkl"))
    monkeypatch.setenv("API_KEY", "test-only")
    features = dict(
        sepal_length=5.1, sepal_width=3.5, petal_length=1.4, petal_width=0.2
    )
    headers = {"X-API-Key": "test-only"}
    with TestClient(main.app) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/ready").status_code == 503
        assert client.post("/predict", json=features).status_code == 401
        assert (
            client.post(
                "/predict", json=features, headers={"X-API-Key": "wrong"}
            ).status_code
            == 403
        )
        assert (
            client.post("/predict", json=features, headers=headers).status_code == 503
        )

        model = Mock()
        model.predict_proba.return_value = [[0.9, 0.1, 0.0]]
        main.app.state.model = model
        assert client.get("/ready").status_code == 200
        response = client.post("/predict", json=features, headers=headers)
        assert response.status_code == 200
        assert response.json()["confidence"] == 0.9
        assert response.json()["input_received"] == features
    assert main.app.state.model is None
