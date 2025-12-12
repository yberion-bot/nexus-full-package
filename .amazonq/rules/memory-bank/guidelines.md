# Development Guidelines

## Code Quality Standards

### Documentation Patterns
**Frequency: 5/5 files analyzed**

All Python modules follow a consistent documentation structure:
- Triple-quoted docstrings at module level with title and description
- Clear section separators using `===` or `---`
- Inline comments for complex logic
- Type hints in function signatures

Example from uck_kernel.py:
```python
"""
UCK Kernel Core Module
======================
Unified Context Kernel: Core orchestrator for the Yberion OS.

- Task scheduling & execution
- Context/memory management
- Metrics collection
- REST API for external access
"""
```

### Logging Standards
**Frequency: 4/5 files analyzed**

Consistent logging configuration across modules:
- Use logging.basicConfig with INFO level
- Format: `[%(asctime)s] MODULE [%(levelname)s]: %(message)s`
- Both file and stream handlers for production code
- Named loggers using `__name__`

Example pattern:
```python
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] UCK [%(levelname)s]: %(message)s',
    handlers=[
        logging.FileHandler('uck_kernel.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)
```

### Import Organization
**Frequency: 5/5 files analyzed**

Imports are organized in three groups with blank lines between:
1. Standard library imports
2. Third-party imports (with try/except for optional dependencies)
3. Local module imports

Example from yberion_os_gui.py:
```python
import sys
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

PYQT_AVAILABLE = False
try:
    from PyQt5.QtWidgets import (...)
    PYQT_AVAILABLE = True
except Exception:
    PYQT_AVAILABLE = False
```

### Error Handling
**Frequency: 5/5 files analyzed**

Graceful degradation for optional dependencies:
- Feature flags (PYQT_AVAILABLE, HAS_QTCHARTS)
- Try/except blocks around imports
- Informative error messages to stderr
- Fallback behavior when dependencies missing

## Structural Conventions

### Class Design Patterns
**Frequency: 4/5 files analyzed**

1. **Dataclasses for Data Models**
   - Use @dataclass decorator for data structures
   - field(default_factory=...) for mutable defaults
   - to_dict() methods for serialization

Example from uck_kernel.py:
```python
@dataclass
class Task:
    """Atomic unit of work in UCK."""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    name: str = ""
    archetype: str = ""
    status: TaskStatus = TaskStatus.PENDING
    created_at: float = field(default_factory=time.time)
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dict."""
        data = asdict(self)
        data['status'] = self.status.value
        return data
```

2. **Enum for State Management**
   - Use Enum for lifecycle states
   - String values for serialization

```python
class TaskStatus(Enum):
    """Task lifecycle states."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
```

3. **Thread-Safe Managers**
   - threading.Lock for shared state
   - Context managers (with statements)
   - Separate public/private methods

```python
class ContextManager:
    def __init__(self, max_size_mb: int = 512):
        self.state: Dict[str, Any] = {}
        self.lock = threading.Lock()
    
    def set(self, key: str, value: Any) -> None:
        with self.lock:
            self.state[key] = value
```

### GUI Architecture
**Frequency: 1/5 files (yberion_os_gui.py)**

PyQt5 GUI follows component-based architecture:
- Separate widget classes for each UI component
- Parent reference pattern for communication
- Consistent styling with inline CSS
- Timer-based updates for dynamic content

Example pattern:
```python
class TaskbarWidget(QWidget):
    def __init__(self, parent: 'YberionOSGUI'):
        super().__init__(parent)
        self.parent = parent
        self.setStyleSheet("""...""")
        self.setup_ui()
    
    def setup_ui(self) -> None:
        """Setup taskbar UI."""
        layout = QHBoxLayout(self)
        # ... widget construction
```

### Singleton Pattern
**Frequency: 2/5 files analyzed**

Global singleton instances for kernel and orchestrator:
```python
_uck_instance: Optional[UCKernel] = None

def get_kernel(config: Optional[Dict[str, Any]] = None) -> UCKernel:
    """Get or create the UCK Kernel singleton."""
    global _uck_instance
    if _uck_instance is None:
        _uck_instance = UCKernel(config)
    return _uck_instance
```

## Naming Conventions

### Variables and Functions
- snake_case for functions, methods, and variables
- UPPER_CASE for constants and feature flags
- Descriptive names: `task_queue`, `metrics_collector`, `context_manager`
- Boolean flags: `is_running`, `PYQT_AVAILABLE`, `HAS_QTCHARTS`

### Classes
- PascalCase for class names
- Descriptive suffixes: `Widget`, `Window`, `Manager`, `Collector`
- Examples: `TaskbarWidget`, `LauncherWindow`, `ContextManager`, `MetricsCollector`

### Type Hints
**Frequency: 5/5 files analyzed**

Comprehensive type hints throughout:
- Function parameters and return types
- Optional types for nullable values
- Generic types (Dict, List, Any) from typing module
- Forward references with string quotes

```python
def submit_task(self, name: str, archetype: str, payload: Dict[str, Any]) -> str:
    """Submit a task for execution."""
    # ...

def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
    """Get the status of a task."""
    # ...
```

## Testing Practices

### Test Structure
**Frequency: 1/5 files (test_phase0.py)**

Comprehensive test suite organization:
- Separate test functions for each component
- Descriptive test names: `test_imports()`, `test_uck_kernel()`
- Visual separators with `=` characters
- Detailed logging of each test step
- Summary report at the end

Example pattern:
```python
def test_uck_kernel():
    """Test UCK Kernel functionality."""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 2: UCK Kernel Functionality")
    logger.info("=" * 60)
    
    try:
        # Test steps with logging
        logger.info("Creating kernel instance...")
        kernel = get_kernel()
        logger.info("✓ Kernel created")
        
        return True
    except Exception as e:
        logger.error(f"✗ Test failed: {e}", exc_info=True)
        return False
```

### Test Execution
- Boolean return values for pass/fail
- Exception handling with exc_info=True
- Summary dictionary tracking all results
- Exit codes: 0 for success, 1 for failure

## Security Practices

### Secret Scanning
**Frequency: 1/5 files (scan_secrets.py)**

Automated secret detection patterns:
- Regex patterns for common secret types
- Recursive directory scanning
- Skip .git and node_modules
- Exit codes for CI/CD integration

Common patterns detected:
```python
PATTERNS = {
    "RSA PRIVATE KEY": re.compile(r"-----BEGIN RSA PRIVATE KEY-----"),
    "OPENSSH PRIVATE KEY": re.compile(r"-----BEGIN OPENSSH PRIVATE KEY-----"),
    "PRIVATE KEY": re.compile(r"-----BEGIN PRIVATE KEY-----"),
    "id_rsa filename": re.compile(r"\bid_rsa\b"),
    "possible token": re.compile(r"GITHUB_TOKEN|AWS_ACCESS_KEY_ID|...", re.I),
}
```

### Error Messages
- Never expose sensitive data in logs
- Use generic placeholders in examples
- Informative but safe error messages

## Configuration Management

### Config Dictionaries
**Frequency: 3/5 files analyzed**

Configuration passed as optional dictionaries:
```python
def __init__(self, config: Optional[Dict[str, Any]] = None):
    self.config = config or {}
    self.context = ContextManager(
        max_size_mb=self.config.get("context_max_mb", 512)
    )
    self.task_queue = TaskQueue(
        num_workers=self.config.get("num_workers", 4)
    )
```

### Default Values
- Use .get() with defaults for optional config
- Sensible defaults: 512 MB context, 4 workers
- Document defaults in docstrings

## Async and Threading

### Background Tasks
**Frequency: 2/5 files analyzed**

Daemon threads for background operations:
```python
def start(self) -> None:
    """Start the kernel."""
    self.is_running = True
    logger.info("UCKernel started")
    
    metrics_thread = threading.Thread(
        target=self._collect_metrics, 
        daemon=True
    )
    metrics_thread.start()

def _collect_metrics(self) -> None:
    """Background thread: collect system metrics every 5 seconds."""
    while self.is_running:
        try:
            # ... collect metrics
        except Exception as e:
            logger.error(f"Error collecting metrics: {e}")
        time.sleep(5)
```

### Thread Safety
- Always use locks for shared state
- Context managers (with statements) for lock acquisition
- Separate lock per manager class

## API Design Patterns

### Method Naming
- Verb-first for actions: `submit_task`, `register_agent`, `start`, `stop`
- Get prefix for queries: `get_status`, `get_metrics`, `get_task_status`
- List prefix for collections: `list_tasks`
- Mark prefix for state changes: `mark_running`, `mark_completed`, `mark_failed`

### Return Types
- IDs for creation operations: `submit_task() -> str`
- Optional for nullable results: `get_task() -> Optional[Task]`
- Dictionaries for serialized data: `to_dict() -> Dict[str, Any]`
- Lists for collections: `list_tasks() -> List[Task]`

## UI/UX Patterns

### Styling
**Frequency: 1/5 files (yberion_os_gui.py)**

Inline CSS with dark theme:
```python
self.setStyleSheet("""
    QWidget {
        background-color: #0c0c0c;
        border-top: 1px solid #333;
    }
    QPushButton {
        background-color: #1a1a1a;
        color: white;
        border: 1px solid #444;
        border-radius: 4px;
        padding: 5px 10px;
    }
    QPushButton:hover {
        background-color: #2d2d2d;
    }
""")
```

### Widget Lifecycle
- setup_ui() method for UI construction
- Separate methods for event handlers
- Timer-based updates for dynamic content
- Lazy initialization for dialog windows

## File Organization

### Module Structure
1. Module docstring with title and description
2. Imports (standard, third-party, local)
3. Constants and feature flags
4. Logging configuration
5. Enums and dataclasses
6. Manager/utility classes
7. Main classes
8. Singleton instances/factories
9. if __name__ == "__main__" block

### Main Entry Points
**Frequency: 4/5 files analyzed**

Consistent main() function pattern:
```python
def main():
    """Main entry point for [component]."""
    # Setup and initialization
    # Run application
    # Exit with appropriate code

if __name__ == "__main__":
    main()
```

## Best Practices Summary

1. **Always use type hints** - Every function should have parameter and return type annotations
2. **Graceful degradation** - Handle missing dependencies with feature flags
3. **Comprehensive logging** - Log all significant operations with appropriate levels
4. **Thread safety** - Use locks for all shared state access
5. **Dataclasses for models** - Use @dataclass for data structures with to_dict() serialization
6. **Singleton pattern** - Use factory functions for global instances
7. **Descriptive naming** - Use clear, descriptive names for all identifiers
8. **Error handling** - Catch exceptions, log with exc_info=True, provide helpful messages
9. **Configuration flexibility** - Accept optional config dicts with sensible defaults
10. **Test everything** - Write comprehensive tests with detailed logging and summaries
