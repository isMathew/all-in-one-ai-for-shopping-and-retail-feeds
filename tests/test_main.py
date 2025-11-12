from app.main import app

def test_hello_world():
    """Test the hello world endpoint."""
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert response.data == b"Hello, World!"
