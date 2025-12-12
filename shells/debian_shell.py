"""
Debian shell adapter (simulation).
"""
import time
from typing import Dict, Any


class DebianShell:
    def __init__(self):
        self.name = "debian"
        self.users = {"debian": {"uid": 1000}}

    def read_file(self, path: str) -> str:
        return f"(debian) read:{path}"

    def write_file(self, path: str, content: str) -> bool:
        time.sleep(0.01)
        return True

    def spawn_process(self, cmd: str, env: Dict[str, Any] = None) -> Dict[str, Any]:
        return {"pid": 4000, "cmd": cmd, "status": "started"}

    def network_send(self, host: str, port: int, data: bytes) -> int:
        return len(data)

    def check_permission(self, user: str, action: str) -> bool:
        return user in self.users
