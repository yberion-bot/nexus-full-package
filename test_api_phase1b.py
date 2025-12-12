"""
Comprehensive API test suite for Phase 1b.

Tests all endpoints with proper kernel initialization.
"""

import unittest
from unittest.mock import MagicMock, patch
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from fastapi.testclient import TestClient
from api_server.main import app, _kernel_instance
from api_server.models import TaskStatus
from uck_kernel import UCKernel
from boot_orchestrator import BootOrchestrator


def setup_test_kernel():
    """Initialize kernel for testing."""
    import api_server.main as main_module
    
    kernel = UCKernel()
    orchestrator = BootOrchestrator(kernel)
    orchestrator.boot()
    
    main_module._kernel_instance = kernel
    main_module._boot_orchestrator = orchestrator
    
    return kernel, orchestrator


class TestTaskEndpoints(unittest.TestCase):
    """Test task management endpoints."""
    
    @classmethod
    def setUpClass(cls):
        """Initialize kernel once for all tests."""
        cls.kernel, cls.orchestrator = setup_test_kernel()
        cls.client = TestClient(app)
    
    def test_submit_task(self):
        """Test task submission endpoint."""
        payload = {
            "name": "test_task",
            "archetype": "senior",
            "payload": {"input": "test"},
            "priority": 5,
            "timeout": 300
        }
        
        response = self.client.post("/api/v1/tasks/submit", json=payload)
        self.assertEqual(response.status_code, 202)
        
        data = response.json()
        self.assertIn("task_id", data)
        self.assertEqual(data["status"], "queued")
    
    def test_submit_task_invalid_priority(self):
        """Test task submission with invalid priority."""
        payload = {
            "name": "test_task",
            "archetype": "senior",
            "payload": {"input": "test"},
            "priority": 15,
            "timeout": 300
        }
        
        response = self.client.post("/api/v1/tasks/submit", json=payload)
        self.assertEqual(response.status_code, 422)
    
    def test_get_task_not_found(self):
        """Test getting non-existent task."""
        response = self.client.get("/api/v1/tasks/task_nonexistent")
        self.assertEqual(response.status_code, 404)
    
    def test_list_tasks_with_filtering(self):
        """Test listing tasks with status filter."""
        response = self.client.get("/api/v1/tasks?status=queued")
        self.assertEqual(response.status_code, 200)


class TestCoreEndpoints(unittest.TestCase):
    """Test LLM core management endpoints."""
    
    @classmethod
    def setUpClass(cls):
        """Initialize kernel once for all tests."""
        cls.kernel, cls.orchestrator = setup_test_kernel()
        cls.client = TestClient(app)
    
    def test_list_cores(self):
        """Test listing cores."""
        response = self.client.get("/api/v1/cores")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn("cores", data)
        self.assertIn("total", data)


class TestAgentEndpoints(unittest.TestCase):
    """Test agent management endpoints."""
    
    @classmethod
    def setUpClass(cls):
        """Initialize kernel once for all tests."""
        cls.kernel, cls.orchestrator = setup_test_kernel()
        cls.client = TestClient(app)
    
    def test_list_agents(self):
        """Test listing agents."""
        response = self.client.get("/api/v1/agents")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn("agents", data)
        self.assertEqual(data["total"], 4)
    
    def test_get_agent(self):
        """Test getting specific agent."""
        response = self.client.get("/api/v1/agents/senior")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data["name"], "senior")
    
    def test_get_agent_not_found(self):
        """Test getting non-existent agent."""
        response = self.client.get("/api/v1/agents/nonexistent")
        self.assertEqual(response.status_code, 404)


class TestSystemEndpoints(unittest.TestCase):
    """Test system management endpoints."""
    
    @classmethod
    def setUpClass(cls):
        """Initialize kernel once for all tests."""
        cls.kernel, cls.orchestrator = setup_test_kernel()
        cls.client = TestClient(app)
    
    def test_system_info(self):
        """Test system info endpoint."""
        response = self.client.get("/api/v1/system/info")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data["api_version"], "v1")
        self.assertIn("python_version", data)
    
    def test_system_stats(self):
        """Test system stats endpoint."""
        response = self.client.get("/api/v1/system/stats")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn("session_stats", data)


class TestRootEndpoints(unittest.TestCase):
    """Test root and health endpoints."""
    
    @classmethod
    def setUpClass(cls):
        """Initialize kernel once for all tests."""
        cls.kernel, cls.orchestrator = setup_test_kernel()
        cls.client = TestClient(app)
    
    def test_root_endpoint(self):
        """Test root endpoint."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data["name"], "Yberion OS API")


class TestErrorHandling(unittest.TestCase):
    """Test error handling and edge cases."""
    
    @classmethod
    def setUpClass(cls):
        """Initialize kernel once for all tests."""
        cls.kernel, cls.orchestrator = setup_test_kernel()
        cls.client = TestClient(app)
    
    def test_invalid_json(self):
        """Test sending invalid JSON."""
        response = self.client.post(
            "/api/v1/tasks/submit",
            json={"invalid": "payload"}
        )
        self.assertEqual(response.status_code, 422)
    
    def test_missing_required_field(self):
        """Test missing required field."""
        response = self.client.post(
            "/api/v1/tasks/submit",
            json={
                "name": "test",
                "archetype": "senior"
            }
        )
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main(verbosity=2)
