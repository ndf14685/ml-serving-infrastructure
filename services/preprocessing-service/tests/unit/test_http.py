from fastapi.testclient import TestClient

from app.main import app


def test_feature_order_and_invalid_values():
    features = dict(
        petal_width=0.2, petal_length=1.4, sepal_width=3.5, sepal_length=5.1
    )
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        response = client.post("/preprocess", json=features)
        assert response.status_code == 200
        assert response.json()["features_array"] == [5.1, 3.5, 1.4, 0.2]
        features["sepal_length"] = -1
        assert client.post("/preprocess", json=features).status_code == 422
        del features["sepal_length"]
        assert client.post("/preprocess", json=features).status_code == 422
