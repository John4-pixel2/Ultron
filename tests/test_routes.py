import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_home_route():
    response = client.get("/")
    assert response.status_code == 200
    assert "Dashboard" in response.text


def test_goals_route():
    response = client.get("/goals")
    assert response.status_code == 200
    assert "Goals" in response.text


def test_roadmap_route():
    response = client.get("/roadmap")
    assert response.status_code == 200
    assert "Roadmap" in response.text
