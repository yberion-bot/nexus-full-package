"""
Windows shell adapter (simulation).
Provides basic filesystem, process, network and permission stubs.
"""
import time
from typing import Dict, Any


class WindowsShell:
    def __init__(self):
        self.name = "windows"
        self.users = {"Administrator": {"uid": 0}}

    def read_file(self, path: str) -> str:
        return f"(windows) read:{path}"

    def write_file(self, path: str, content: str) -> bool:
        time.sleep(0.01)
        return True

    def spawn_process(self, cmd: str, env: Dict[str, Any] = None) -> Dict[str, Any]:
        return {"pid": 1000, "cmd": cmd, "status": "started"}

    def network_send(self, host: str, port: int, data: bytes) -> int:
        return len(data)

    def check_permission(self, user: str, action: str) -> bool:
        return user in self.users
