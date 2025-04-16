# tests/test_subdomain_middleware.py
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.middleware.subdomain import SubdomainMiddleware


def test_subdomain_extraction():
    app = FastAPI()
    app.add_middleware(SubdomainMiddleware, base_domain="example.com")

    @app.get("/test")
    def get_subdomain(request):
        return {"subdomain": request.state.subdomain}

    client = TestClient(app)

    # Test with subdomain
    response = client.get("/test", headers={"host": "tenant1.example.com"})
    assert response.status_code == 200
    assert response.json() == {"subdomain": "tenant1"}

    # Test with no subdomain
    response = client.get("/test", headers={"host": "example.com"})
    assert response.status_code == 200
    assert response.json() == {"subdomain": None}
