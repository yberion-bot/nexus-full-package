"""
Yberion OS Phase 0 - Verification & Quick Test
===============================================
Validates that all Phase 0 components are working correctly.
"""

import sys
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_imports():
    """Test that all modules can be imported."""
    logger.info("=" * 60)
    logger.info("TEST 1: Import Verification")
    logger.info("=" * 60)
    
    try:
        logger.info("Importing uck_kernel...")
        from uck_kernel import get_kernel, Task, TaskStatus
        logger.info("✓ uck_kernel imported successfully")
    except ImportError as e:
        logger.error(f"✗ Failed to import uck_kernel: {e}")
        return False
    
    try:
        logger.info("Importing yberion_os_gui...")
        from yberion_os_gui import PYQT_AVAILABLE, YberionOSGUI
        if PYQT_AVAILABLE:
            logger.info("✓ yberion_os_gui imported successfully (PyQt5 available)")
        else:
            logger.warning("⚠ yberion_os_gui available but PyQt5 not installed")
    except ImportError as e:
        logger.error(f"✗ Failed to import yberion_os_gui: {e}")
        return False
    
    try:
        logger.info("Importing yberion_os_main...")
        from yberion_os_main import get_orchestrator, YberionOSOrchestrator
        logger.info("✓ yberion_os_main imported successfully")
    except ImportError as e:
        logger.error(f"✗ Failed to import yberion_os_main: {e}")
        return False
    
    return True


def test_uck_kernel():
    """Test UCK Kernel functionality."""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 2: UCK Kernel Functionality")
    logger.info("=" * 60)
    
    try:
        from uck_kernel import get_kernel, TaskStatus
        
        logger.info("Creating kernel instance...")
        kernel = get_kernel()
        
        logger.info("Starting kernel...")
        kernel.start()
        time.sleep(1)
        
        logger.info("Registering agents...")
        kernel.register_agent("senior-1", "Senior", {"budget": 500})
        kernel.register_agent("junior-1", "Junior", {"budget": 300})
        logger.info("✓ Agents registered")
        
        logger.info("Submitting test task...")
        task_id = kernel.submit_task("Test Task", "Senior", {"msg": "hello"})
        logger.info(f"✓ Task submitted: {task_id}")
        
        logger.info("Checking kernel status...")
        status = kernel.get_status()
        logger.info(f"✓ Kernel status: {status['tasks_total']} tasks, {len(status['active_agents'])} agents")
        
        logger.info("Checking task status...")
        task_status = kernel.get_task_status(task_id)
        logger.info(f"✓ Task status: {task_status['status']}")
        
        logger.info("Checking metrics...")
        metrics = kernel.get_metrics()
        logger.info(f"✓ Metrics: {metrics}")
        
        logger.info("Stopping kernel...")
        kernel.stop()
        logger.info("✓ Kernel stopped")
        
        return True
    
    except Exception as e:
        logger.error(f"✗ Kernel test failed: {e}", exc_info=True)
        return False


def test_orchestrator():
    """Test Orchestrator functionality."""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 3: Orchestrator Functionality")
    logger.info("=" * 60)
    
    try:
        from yberion_os_main import YberionOSOrchestrator
        
        logger.info("Creating orchestrator (headless mode)...")
        orch = YberionOSOrchestrator(headless=True)
        logger.info("✓ Orchestrator created")
        
        logger.info("Initializing kernel...")
        orch.initialize_kernel()
        logger.info("✓ Kernel initialized")
        
        logger.info("Registering agents...")
        orch.register_agents()
        logger.info(f"✓ {len(orch.agents_config)} agents registered")
        
        logger.info("Getting kernel status...")
        status = orch.get_kernel_status()
        logger.info(f"✓ Kernel uptime: {status['uptime_seconds']:.1f}s")
        
        logger.info("Submitting task through orchestrator...")
        task_id = orch.submit_task("Test via Orchestrator", "Senior", {})
        logger.info(f"✓ Task submitted: {task_id}")
        
        logger.info("Getting metrics...")
        metrics = orch.get_metrics()
        logger.info(f"✓ Metrics retrieved")
        
        logger.info("Stopping orchestrator...")
        orch.stop()
        logger.info("✓ Orchestrator stopped")
        
        return True
    
    except Exception as e:
        logger.error(f"✗ Orchestrator test failed: {e}", exc_info=True)
        return False


def test_gui_imports():
    """Test GUI component imports."""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 4: GUI Components (Import Only)")
    logger.info("=" * 60)
    
    try:
        from yberion_os_gui import PYQT_AVAILABLE
        
        if not PYQT_AVAILABLE:
            logger.warning("⚠ PyQt5 not available - GUI tests skipped")
            logger.info("  To install: pip install PyQt5")
            return True
        
        logger.info("PyQt5 is available")
        logger.info("✓ GUI components can be imported")
        logger.info("  (Full GUI test requires display; skipping interactive test)")
        
        return True
    
    except Exception as e:
        logger.error(f"✗ GUI import test failed: {e}", exc_info=True)
        return False


def main():
    """Run all tests."""
    logger.info("\n" + "🌟" * 30)
    logger.info("YBERION OS PHASE 0 - VERIFICATION TEST")
    logger.info("🌟" * 30 + "\n")
    
    results = {
        "Imports": test_imports(),
        "UCK Kernel": test_uck_kernel(),
        "Orchestrator": test_orchestrator(),
        "GUI Components": test_gui_imports(),
    }
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("TEST SUMMARY")
    logger.info("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status}: {test_name}")
    
    logger.info("=" * 60)
    logger.info(f"Result: {passed}/{total} tests passed")
    logger.info("=" * 60 + "\n")
    
    if passed == total:
        logger.info("🎉 ALL TESTS PASSED! Yberion OS Phase 0 is ready.")
        logger.info("\nNext steps:")
        logger.info("  1. Run: python yberion_os_main.py")
        logger.info("  2. Or run in headless: python yberion_os_main.py --headless")
        return 0
    else:
        logger.error(f"❌ {total - passed} test(s) failed. See above for details.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
