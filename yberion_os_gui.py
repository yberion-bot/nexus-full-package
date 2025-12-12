"""
Yberion OS GUI Framework
========================
Windows-style desktop environment with taskbar, launcher, and system widgets.

Built with PyQt5 for cross-platform compatibility & Windows aesthetics.
"""

import sys
import json
import logging
import threading
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

PYQT_AVAILABLE = False
HAS_QTCHARTS = False
try:
    # Import core Qt modules first (QtCharts is optional)
    from PyQt5.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QPushButton, QLabel, QSystemTrayIcon, QMenu, QDialog, QTextEdit,
        QTabWidget, QTableWidget, QTableWidgetItem
    )
    from PyQt5.QtCore import Qt, QTimer, QSize, pyqtSignal, QThread
    from PyQt5.QtGui import QIcon, QColor, QFont, QPixmap
    PYQT_AVAILABLE = True
    try:
        from PyQt5.QtCharts import QChart, QChartView, QLineSeries
        HAS_QTCHARTS = True
    except Exception:
        HAS_QTCHARTS = False
except Exception:
    import sys
    PYQT_AVAILABLE = False
    HAS_QTCHARTS = False
    print("WARNING: PyQt5 not available for GUI mode", file=sys.stderr)
# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] GUI [%(levelname)s]: %(message)s'
)
logger = logging.getLogger(__name__)


class SystemTrayWidget:
    """Manages system tray icon & menu."""
    
    def __init__(self, parent: 'YberionOSGUI'):
        self.parent = parent
        self.tray_icon = QSystemTrayIcon(parent)
        self.setup_tray()
    
    def setup_tray(self) -> None:
        """Setup system tray icon and menu."""
        # Create menu
        menu = QMenu(self.parent)
        
        show_action = menu.addAction("Show Yberion")
        show_action.triggered.connect(self.parent.show)
        
        menu.addSeparator()
        
        metrics_action = menu.addAction("System Metrics")
        metrics_action.triggered.connect(self.parent.show_metrics_window)
        
        menu.addSeparator()
        
        exit_action = menu.addAction("Exit")
        exit_action.triggered.connect(self.parent.exit_app)
        
        self.tray_icon.setContextMenu(menu)
        self.tray_icon.show()


class TaskbarWidget(QWidget):
    """Windows-style taskbar at the bottom of the screen."""
    
    def __init__(self, parent: 'YberionOSGUI'):
        super().__init__(parent)
        self.parent = parent
        self.setStyleSheet("""
            QWidget {
                background-color: #0c0c0c;
                border-top: 1px solid #333;
            }
        """)
        self.setup_ui()
    
    def setup_ui(self) -> None:
        """Setup taskbar UI."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 5, 10, 5)
        layout.setSpacing(10)
        
        # Start menu button
        start_btn = QPushButton("🪟 Start")
        start_btn.setStyleSheet("""
            QPushButton {
                background-color: #1a1a1a;
                color: white;
                border: 1px solid #444;
                border-radius: 4px;
                padding: 5px 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2d2d2d;
            }
            QPushButton:pressed {
                background-color: #1a1a1a;
            }
        """)
        start_btn.clicked.connect(self.parent.show_launcher)
        layout.addWidget(start_btn)
        
        # Spacer (middle)
        spacer_label = QLabel()
        layout.addWidget(spacer_label, 1)
        
        # System tray area (right side)
        # Clock
        self.clock_label = QLabel()
        self.clock_label.setStyleSheet("color: #ddd; font-size: 12px;")
        self.update_clock()
        layout.addWidget(self.clock_label)
        
        # Status indicator
        self.status_label = QLabel("● Online")
        self.status_label.setStyleSheet("color: #00aa00; font-size: 11px;")
        layout.addWidget(self.status_label)
        
        # Setup clock update timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_clock)
        self.timer.start(1000)  # Update every second
    
    def update_clock(self) -> None:
        """Update clock display."""
        now = datetime.now().strftime("%H:%M:%S")
        self.clock_label.setText(now)


class LauncherWindow(QDialog):
    """Yberion Application Launcher & Control Panel."""
    
    def __init__(self, parent: 'YberionOSGUI'):
        super().__init__(parent)
        self.parent = parent
        self.setWindowTitle("Yberion Launcher")
        self.setGeometry(100, 100, 600, 500)
        self.setStyleSheet("""
            QDialog {
                background-color: #f0f0f0;
            }
            QTabWidget::pane {
                border: 1px solid #ccc;
            }
        """)
        self.setup_ui()
    
    def setup_ui(self) -> None:
        """Setup launcher UI with tabs."""
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("Yberion OS Control Panel")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Tab widget
        tabs = QTabWidget()
        
        # Tab 1: Dashboard
        dashboard_widget = QWidget()
        dashboard_layout = QVBoxLayout(dashboard_widget)
        dashboard_layout.addWidget(QLabel("📊 System Dashboard"))
        dashboard_layout.addWidget(QLabel("Kernel Status: Running"))
        dashboard_layout.addWidget(QLabel("Active Agents: 3"))
        dashboard_layout.addWidget(QLabel("Tasks in Queue: 0"))
        dashboard_layout.addStretch()
        tabs.addTab(dashboard_widget, "Dashboard")
        
        # Tab 2: Agents
        agents_widget = QWidget()
        agents_layout = QVBoxLayout(agents_widget)
        agents_layout.addWidget(QLabel("🤖 Active Agents"))
        
        self.agents_table = QTableWidget()
        self.agents_table.setColumnCount(3)
        self.agents_table.setHorizontalHeaderLabels(["Agent", "Archetype", "Status"])
        self.agents_table.insertRow(0)
        self.agents_table.setItem(0, 0, QTableWidgetItem("senior-1"))
        self.agents_table.setItem(0, 1, QTableWidgetItem("Senior"))
        self.agents_table.setItem(0, 2, QTableWidgetItem("Idle"))
        agents_layout.addWidget(self.agents_table)
        tabs.addTab(agents_widget, "Agents")
        
        # Tab 3: Console
        console_widget = QWidget()
        console_layout = QVBoxLayout(console_widget)
        console_layout.addWidget(QLabel("📝 System Log"))
        
        self.console_text = QTextEdit()
        self.console_text.setReadOnly(True)
        self.console_text.setText("[INFO] Yberion OS started\n[INFO] Kernel initialized\n[INFO] Ready for tasks")
        console_layout.addWidget(self.console_text)
        tabs.addTab(console_widget, "Console")
        
        layout.addWidget(tabs)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        start_btn = QPushButton("▶ Start Task")
        start_btn.clicked.connect(self.start_task)
        button_layout.addWidget(start_btn)
        
        metrics_btn = QPushButton("📊 Metrics")
        metrics_btn.clicked.connect(self.parent.show_metrics_window)
        button_layout.addWidget(metrics_btn)
        
        close_btn = QPushButton("✕ Close")
        close_btn.clicked.connect(self.close)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
    
    def start_task(self) -> None:
        """Placeholder for task submission."""
        logger.info("Start task clicked")
        # Submit a sample task asynchronously to avoid blocking the UI
        try:
            orchestrator = getattr(self.parent, 'orchestrator', None)
            if orchestrator is None:
                self.console_text.append("[WARN] Orchestrator not connected; cannot submit task")
                return

            def submit():
                try:
                    payload = {"prompt": "Hello from GUI", "llm": "small_cpu"}
                    task_id = orchestrator.submit_task("GUI Task", "Junior", payload)
                    ts = datetime.now().strftime('%H:%M:%S')
                    self.console_text.append(f"[{ts}] Submitted task {task_id}\n")
                except Exception as e:
                    self.console_text.append(f"[ERROR] Failed to submit task: {e}\n")

            t = threading.Thread(target=submit, daemon=True)
            t.start()
        except Exception as e:
            logger.error(f"Error in start_task: {e}")


class MetricsWindow(QDialog):
    """System Metrics & Monitoring Dashboard."""
    
    def __init__(self, parent: 'YberionOSGUI'):
        super().__init__(parent)
        self.parent = parent
        self.setWindowTitle("System Metrics")
        self.setGeometry(150, 150, 700, 500)
        self.setStyleSheet("background-color: #f5f5f5;")
        self.setup_ui()
    
    def setup_ui(self) -> None:
        """Setup metrics UI."""
        layout = QVBoxLayout(self)
        
        title = QLabel("📊 System Metrics")
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Metrics grid
        metrics_layout = QHBoxLayout()
        
        # Left column
        left_col = QVBoxLayout()
        left_col.addWidget(QLabel("CPU Usage: 12%"))
        left_col.addWidget(QLabel("Memory: 256 MB / 1024 MB"))
        left_col.addWidget(QLabel("Uptime: 2h 15m"))
        metrics_layout.addLayout(left_col)
        
        # Right column
        right_col = QVBoxLayout()
        right_col.addWidget(QLabel("Tasks Running: 0"))
        right_col.addWidget(QLabel("Tasks Completed: 5"))
        right_col.addWidget(QLabel("Network I/O: 0 Mbps"))
        metrics_layout.addLayout(right_col)
        
        layout.addLayout(metrics_layout)
        
        # Chart placeholder
        chart_label = QLabel("📈 Performance Graph (Placeholder)")
        chart_label.setStyleSheet("color: #666; font-style: italic;")
        layout.addWidget(chart_label)
        
        layout.addStretch()
        
        # Close button
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)


class YberionOSGUI(QMainWindow):
    """
    Main Yberion OS GUI window.
    
    Implements Windows-style desktop with taskbar, launcher, and system widgets.
    """
    
    def __init__(self, orchestrator=None):
        super().__init__()
        # Orchestrator provides access to kernel, boot orchestrator, etc.
        self.orchestrator = orchestrator
        self.setWindowTitle("Yberion OS")
        self.setGeometry(0, 0, 1280, 720)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1a1a1a;
            }
        """)
        
        self.launcher_window: Optional[LauncherWindow] = None
        self.metrics_window: Optional[MetricsWindow] = None
        
        self.setup_ui()
        self.setup_tray()
        # Start periodic refresh to display live kernel state if available
        self._refresh_timer = QTimer()
        self._refresh_timer.timeout.connect(self.refresh_status)
        self._refresh_timer.start(1000)

        logger.info("Yberion OS GUI initialized")
    
    def setup_ui(self) -> None:
        """Setup main window UI."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Main content area (empty for now, can add widgets)
        content = QLabel("")
        content.setStyleSheet("background-color: #1a1a1a;")
        layout.addWidget(content, 1)
        
        # Taskbar at bottom
        self.taskbar = TaskbarWidget(self)
        self.taskbar.setFixedHeight(40)
        layout.addWidget(self.taskbar)
    
    def setup_tray(self) -> None:
        """Setup system tray."""
        self.tray = SystemTrayWidget(self)
    
    def show_launcher(self) -> None:
        """Show the launcher window."""
        if self.launcher_window is None:
            self.launcher_window = LauncherWindow(self)
        self.launcher_window.show()
        self.launcher_window.raise_()
        self.launcher_window.activateWindow()
    
    def show_metrics_window(self) -> None:
        """Show the metrics window."""
        if self.metrics_window is None:
            self.metrics_window = MetricsWindow(self)
        self.metrics_window.show()
        self.metrics_window.raise_()
        self.metrics_window.activateWindow()
    
    def exit_app(self) -> None:
        """Exit the application."""
        logger.info("Exiting Yberion OS")
        sys.exit(0)
    
    def changeEvent(self, event) -> None:
        """Handle window state changes."""
        if event.type() == 99:  # QEvent.WindowStateChange
            if self.isMinimized():
                self.hide()
                event.ignore()

    def refresh_status(self) -> None:
        """Refresh GUI widgets from orchestrator/kernel status."""
        try:
            if not self.orchestrator:
                return
            kernel_status = {}
            if hasattr(self.orchestrator, 'get_kernel_status'):
                kernel_status = self.orchestrator.get_kernel_status() or {}

            # Update taskbar status
            agents = kernel_status.get('active_agents', [])
            tasks = kernel_status.get('tasks_total', 0)
            status_text = f"● Online — Agents: {len(agents)} Tasks: {tasks}"
            self.taskbar.status_label.setText(status_text)

            # Update agents table
            if hasattr(self, 'agents_table'):
                self.agents_table.setRowCount(0)
                for i, agent in enumerate(agents):
                    self.agents_table.insertRow(i)
                    self.agents_table.setItem(i, 0, QTableWidgetItem(agent))
                    # simple archetype placeholder
                    self.agents_table.setItem(i, 1, QTableWidgetItem('Unknown'))
                    self.agents_table.setItem(i, 2, QTableWidgetItem('Idle'))

            # Append a short status to console
            if hasattr(self, 'console_text') and kernel_status:
                ts = datetime.now().strftime('%H:%M:%S')
                line = f"[{ts}] status: agents={len(agents)} tasks={tasks}\n"
                self.console_text.moveCursor(self.console_text.textCursor().End)
                self.console_text.insertPlainText(line)
        except Exception:
            pass

    def on_task_status_update(self, tasks_status: Dict[str, Dict[str, Any]]) -> None:
        """Callback from TaskProgressBridge with live task status updates."""
        try:
            if not tasks_status:
                return
            
            # Update launcher window if open
            if hasattr(self, 'launcher_window') and self.launcher_window:
                launcher = self.launcher_window
                if hasattr(launcher, 'console_text'):
                    # Show running tasks in the console
                    for task_id, task_info in tasks_status.items():
                        status = task_info.get('status', 'unknown')
                        if status == 'running':
                            ts = datetime.now().strftime('%H:%M:%S')
                            line = f"[{ts}] ▶ Task {task_id[:8]} ({task_info.get('name')}): {status}\n"
                            launcher.console_text.moveCursor(launcher.console_text.textCursor().End)
                            launcher.console_text.insertPlainText(line)
                        elif status == 'completed':
                            ts = datetime.now().strftime('%H:%M:%S')
                            result = task_info.get('result', {})
                            line = f"[{ts}] ✓ Task {task_id[:8]} completed: {result}\n"
                            launcher.console_text.moveCursor(launcher.console_text.textCursor().End)
                            launcher.console_text.insertPlainText(line)
                        elif status == 'failed':
                            ts = datetime.now().strftime('%H:%M:%S')
                            error = task_info.get('error', 'unknown')
                            line = f"[{ts}] ✗ Task {task_id[:8]} failed: {error}\n"
                            launcher.console_text.moveCursor(launcher.console_text.textCursor().End)
                            launcher.console_text.insertPlainText(line)
        except Exception:
            pass


def main():
    """Main entry point for Yberion OS GUI."""
    if not PYQT_AVAILABLE:
        print("ERROR: PyQt5 required. Install with: pip install PyQt5")
        return
    
    app = QApplication(sys.argv)
    
    # Create and show main window
    window = YberionOSGUI()
    window.show()
    
    logger.info("Yberion OS GUI launched")
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
