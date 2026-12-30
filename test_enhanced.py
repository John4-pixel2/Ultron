from run_scenarios import MockAIClient


def test_mock_ai_client_success():
    """Test successful response from MockAIClient."""
    client = MockAIClient(failure_rate=0.0)
    response = client.get_text_response("test", "test")
    assert response["success"] is True
    assert "content" in response
    print("MockAIClient success test passed")


if __name__ == "__main__":
    test_mock_ai_client_success()
