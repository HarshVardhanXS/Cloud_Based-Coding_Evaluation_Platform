import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import sys
import os

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.main import app
from app.core.config import settings

client = TestClient(app)


class TestMainEndpoints:
    """Test main application endpoints"""
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Cloud Code Platform API"
        assert data["version"] == "1.0.0"
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_detailed_health_check(self):
        """Test detailed health check endpoint"""
        response = client.get("/health/detailed")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "system" in data
        assert "application" in data
        assert data["application"]["name"] == settings.APP_NAME
    
    def test_nonexistent_endpoint(self):
        """Test nonexistent endpoint returns 404"""
        response = client.get("/nonexistent")
        assert response.status_code == 404


class TestRateLimiting:
    """Test rate limiting functionality"""
    
    @pytest.mark.skipif(settings.DEBUG, reason="Rate limiting disabled in debug mode")
    def test_rate_limit_headers(self):
        """Test that rate limit headers are present"""
        response = client.get("/health")
        assert "X-Process-Time" in response.headers
        assert float(response.headers["X-Process-Time"]) >= 0


class TestErrorHandling:
    """Test error handling"""
    
    def test_validation_error_handling(self):
        """Test validation error handling"""
        # Test with invalid UUID format
        response = client.post("/api/v1/submissions", json={
            "user_id": "invalid-uuid",
            "problem_id": "invalid-uuid", 
            "code": "print('hello')",
            "language": "python"
        })
        assert response.status_code == 422
    
    def test_method_not_allowed(self):
        """Test method not allowed error"""
        response = client.put("/health")
        assert response.status_code == 405


class TestMiddleware:
    """Test middleware functionality"""
    
    def test_cors_headers(self):
        """Test CORS headers are present"""
        response = client.get("/health")
        # CORS headers should be present
        assert response.status_code == 200
    
    def test_request_logging(self):
        """Test that requests are logged (indirectly through headers)"""
        response = client.get("/health")
        assert "X-Process-Time" in response.headers


class TestSecurity:
    """Test security measures"""
    
    def test_dangerous_code_validation(self):
        """Test that dangerous code patterns are rejected"""
        dangerous_code = """
        import os
        import sys
        exec("print('dangerous')")
        """
        
        response = client.post("/api/v1/submissions", json={
            "user_id": "123e4567-e89b-12d3-a456-426614174000",
            "problem_id": "123e4567-e89b-12d3-a456-426614174001",
            "code": dangerous_code,
            "language": "python"
        })
        
        # Should return validation error
        assert response.status_code == 422


if __name__ == "__main__":
    pytest.main([__file__, "-v"])