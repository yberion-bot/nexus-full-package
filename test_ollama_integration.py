"""
Test suite for Ollama integration and LLM backend manager.

Tests:
1. OllamaLLMCore initialization and health check
2. Task execution with mock Ollama
3. LLMCoreManager registration and routing
4. Integration with existing LLM stubs
"""

import unittest
import logging
import json
import os
from unittest.mock import Mock, patch, MagicMock
from llm_backends.ollama_core import OllamaLLMCore
from llm_backends.config import OllamaConfig, LLMConfig
from llm_backends.manager import LLMCoreManager

# Setup logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


class TestOllamaLLMCore(unittest.TestCase):
    """Test OllamaLLMCore class."""
    
    def setUp(self):
        """Create mock Ollama core (skip real API calls)."""
        self.core = OllamaLLMCore(
            core_id="test_ollama",
            api_url="http://localhost:11434",
            model="llama2",
            timeout=5,
            max_retries=2
        )
    
    @patch('llm_backends.ollama_core.requests.get')
    def test_health_check_success(self, mock_get):
        """Test successful health check."""
        mock_response = Mock()
        mock_response.json.return_value = {
            "models": [
                {"name": "llama2:latest"},
                {"name": "mistral:latest"}
            ]
        }
        mock_get.return_value = mock_response
        
        result = self.core.health_check()
        self.assertTrue(result)
        logger.info("✓ PASS: Ollama health check success")
    
    @patch('llm_backends.ollama_core.requests.get')
    def test_health_check_failure_connection(self, mock_get):
        """Test health check with connection error."""
        import requests
        mock_get.side_effect = requests.exceptions.ConnectionError("Connection refused")
        
        result = self.core.health_check()
        self.assertFalse(result)
        logger.info("✓ PASS: Ollama health check connection error handled")
    
    @patch('llm_backends.ollama_core.requests.post')
    def test_execute_task_success(self, mock_post):
        """Test successful task execution."""
        mock_response = Mock()
        mock_response.json.return_value = {
            "response": "This is a test response from Ollama.",
            "eval_count": 10,
            "prompt_eval_count": 5
        }
        mock_post.return_value = mock_response
        
        task_payload = {
            "task_id": "test-001",
            "input": "What is 2+2?",
            "archetype": "senior"
        }
        
        result = self.core.execute_task(task_payload)
        
        self.assertIn("result", result)
        self.assertEqual(result["tokens_used"], 15)
        self.assertEqual(result["model"], "llama2")
        self.assertEqual(result["core_id"], "test_ollama")
        self.assertGreaterEqual(result["latency_seconds"], 0)
        logger.info(f"✓ PASS: Task execution success - {result}")
    
    @patch('llm_backends.ollama_core.requests.post')
    def test_execute_task_missing_input(self, mock_post):
        """Test task execution with missing input."""
        task_payload = {
            "task_id": "test-002",
            "archetype": "senior"
        }
        
        with self.assertRaises(ValueError):
            self.core.execute_task(task_payload)
        
        logger.info("✓ PASS: Task execution rejects missing input")
    
    @patch('llm_backends.ollama_core.requests.post')
    def test_execute_task_retry_logic(self, mock_post):
        """Test retry logic on timeout."""
        import requests
        mock_post.side_effect = [
            requests.exceptions.Timeout(),
            Mock(json=lambda: {
                "response": "Success on retry",
                "eval_count": 5,
                "prompt_eval_count": 3
            })
        ]
        
        task_payload = {
            "task_id": "test-003",
            "input": "Retry test"
        }
        
        result = self.core.execute_task(task_payload)
        self.assertEqual(result["result"], "Success on retry")
        logger.info("✓ PASS: Task execution retry logic works")
    
    def test_get_status(self):
        """Test core status reporting."""
        self.core.tasks_executed = 5
        self.core.tasks_failed = 1
        
        status = self.core.get_status()
        
        self.assertEqual(status["core_id"], "test_ollama")
        self.assertEqual(status["tasks_executed"], 5)
        self.assertEqual(status["tasks_failed"], 1)
        self.assertAlmostEqual(status["success_rate"], 80.0)
        logger.info(f"✓ PASS: Core status - {status}")


class TestLLMConfig(unittest.TestCase):
    """Test LLMConfig classes."""
    
    def test_ollama_config_defaults(self):
        """Test OllamaConfig default values."""
        config = OllamaConfig()
        
        self.assertEqual(config.api_url, "http://localhost:11434")
        self.assertEqual(config.timeout, 60)
        self.assertIn("senior", config.models)
        logger.info("✓ PASS: OllamaConfig defaults correct")
    
    def test_llm_config_from_dict(self):
        """Test LLMConfig initialization."""
        config = LLMConfig()
        
        self.assertTrue(config.backends["ollama"])
        self.assertIn("senior", config.routing)
        logger.info("✓ PASS: LLMConfig initialization correct")
    
    def test_llm_config_serialization(self):
        """Test LLMConfig to/from dict."""
        config = LLMConfig()
        config_dict = config.to_dict()
        
        self.assertIn("backends", config_dict)
        self.assertIn("ollama", config_dict)
        self.assertIn("routing", config_dict)
        logger.info(f"✓ PASS: LLMConfig serialization correct - {json.dumps(config_dict, indent=2)}")


class TestLLMCoreManager(unittest.TestCase):
    """Test LLMCoreManager class."""
    
    def setUp(self):
        """Create manager and mock cores."""
        self.manager = LLMCoreManager()
        
        # Create mock cores
        self.mock_ollama_big = Mock()
        self.mock_ollama_big.health_check.return_value = True
        self.mock_ollama_big.get_status.return_value = {
            "core_id": "ollama_big",
            "tasks_executed": 10,
            "tasks_failed": 1,
            "total_tokens": 1000
        }
        
        self.mock_ollama_small = Mock()
        self.mock_ollama_small.health_check.return_value = True
        self.mock_ollama_small.get_status.return_value = {
            "core_id": "ollama_small",
            "tasks_executed": 5,
            "tasks_failed": 0,
            "total_tokens": 500
        }
    
    def test_register_core(self):
        """Test core registration."""
        self.manager.register_core("ollama_big", self.mock_ollama_big)
        
        self.assertIn("ollama_big", self.manager.list_cores())
        logger.info("✓ PASS: Core registration works")
    
    def test_register_duplicate_core_fails(self):
        """Test duplicate core registration fails."""
        self.manager.register_core("ollama_big", self.mock_ollama_big)
        
        with self.assertRaises(ValueError):
            self.manager.register_core("ollama_big", self.mock_ollama_small)
        
        logger.info("✓ PASS: Duplicate core registration rejected")
    
    def test_routing_rule(self):
        """Test routing rule configuration."""
        self.manager.register_core("ollama_big", self.mock_ollama_big)
        self.manager.set_routing_rule("senior", "ollama_big")
        
        self.assertEqual(self.manager.routing_rules["senior"], "ollama_big")
        logger.info("✓ PASS: Routing rule set correctly")
    
    def test_select_core_explicit_preference(self):
        """Test explicit core preference."""
        self.manager.register_core("ollama_big", self.mock_ollama_big)
        self.manager.register_core("ollama_small", self.mock_ollama_small)
        
        core = self.manager.select_core_for_task("senior", core_preference="ollama_small")
        
        self.assertEqual(core, self.mock_ollama_small)
        logger.info("✓ PASS: Explicit core preference works")
    
    def test_select_core_routing_rule(self):
        """Test routing rule selection."""
        self.manager.register_core("ollama_big", self.mock_ollama_big)
        self.manager.register_core("ollama_small", self.mock_ollama_small)
        self.manager.set_routing_rule("senior", "ollama_big")
        
        core = self.manager.select_core_for_task("senior")
        
        self.assertEqual(core, self.mock_ollama_big)
        logger.info("✓ PASS: Routing rule selection works")
    
    def test_select_core_fallback(self):
        """Test fallback to any healthy core."""
        self.manager.register_core("ollama_big", self.mock_ollama_big)
        
        core = self.manager.select_core_for_task("unknown_archetype")
        
        self.assertEqual(core, self.mock_ollama_big)
        logger.info("✓ PASS: Fallback core selection works")
    
    def test_select_core_no_cores_available(self):
        """Test error when no cores available."""
        with self.assertRaises(ValueError):
            self.manager.select_core_for_task("senior")
        
        logger.info("✓ PASS: Error raised when no cores available")
    
    def test_aggregated_metrics(self):
        """Test aggregated metrics across cores."""
        self.manager.register_core("ollama_big", self.mock_ollama_big)
        self.manager.register_core("ollama_small", self.mock_ollama_small)
        
        metrics = self.manager.get_aggregated_metrics()
        
        self.assertEqual(metrics["registered_cores"], 2)
        self.assertEqual(metrics["total_tasks_executed"], 15)
        self.assertEqual(metrics["total_tasks_failed"], 1)
        self.assertEqual(metrics["total_tokens_used"], 1500)
        logger.info(f"✓ PASS: Aggregated metrics - {metrics}")


class TestIntegration(unittest.TestCase):
    """Integration tests."""
    
    @patch('llm_backends.ollama_core.requests.get')
    @patch('llm_backends.ollama_core.requests.post')
    def test_end_to_end_ollama_execution(self, mock_post, mock_get):
        """Test end-to-end Ollama execution flow."""
        # Setup health check response
        mock_get.return_value = Mock(json=lambda: {
            "models": [{"name": "llama2:latest"}]
        })
        
        # Setup task execution response
        mock_post.return_value = Mock(json=lambda: {
            "response": "The answer is 4",
            "eval_count": 5,
            "prompt_eval_count": 3
        })
        
        # Create manager and Ollama core
        manager = LLMCoreManager()
        core = OllamaLLMCore(
            core_id="ollama_big",
            model="llama2"
        )
        
        manager.register_core("ollama_big", core)
        manager.set_routing_rule("senior", "ollama_big")
        
        # Submit task
        selected_core = manager.select_core_for_task("senior")
        result = selected_core.execute_task({
            "task_id": "integration-001",
            "input": "What is 2+2?"
        })
        
        self.assertIn("result", result)
        self.assertEqual(result["tokens_used"], 8)
        logger.info(f"✓ PASS: End-to-end execution - {result}")


def run_all_tests():
    """Run all tests and report results."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestOllamaLLMCore))
    suite.addTests(loader.loadTestsFromTestCase(TestLLMConfig))
    suite.addTests(loader.loadTestsFromTestCase(TestLLMCoreManager))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Summary
    print("\n" + "=" * 70)
    print(f"PHASE 1.1: OLLAMA INTEGRATION TEST SUITE")
    print("=" * 70)
    print(f"Tests run: {result.testsRun}")
    print(f"Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failed: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.wasSuccessful():
        print("\n[OK] ALL TESTS PASSED - Ollama integration ready!")
    else:
        print("\n[FAIL] SOME TESTS FAILED - Review output above")
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
