"""
Mac shell adapter (simulation).
"""
import time
from typing import Dict, Any


class MacShell:
    def __init__(self):
        self.name = "mac"
        self.users = {"admin": {"uid": 0}}

    def read_file(self, path: str) -> str:
        return f"(mac) read:{path}"

    def write_file(self, path: str, content: str) -> bool:
        time.sleep(0.01)
        return True

    def spawn_process(self, cmd: str, env: Dict[str, Any] = None) -> Dict[str, Any]:
        return {"pid": 3000, "cmd": cmd, "status": "started"}

    def network_send(self, host: str, port: int, data: bytes) -> int:
        return len(data)

    def check_permission(self, user: str, action: str) -> bool:
        return user in self.users
