import time
import threading
import queue
import uuid

class UCKKernel:
    def __init__(self):
        self.kernel_id = str(uuid.uuid4())
        self.modules = {}
        self.event_bus = queue.Queue()
        self.running = False
        self.subagents = []
        self.scheduler_interval = 0.1
        self._log("Kernel initialized")

    def _log(self, msg):
        print(f"[UCK][{int(time.time())}] {msg}")

    def register_module(self, name, module_obj):
        self.modules[name] = module_obj
        self._log(f"Module registered: {name}")

    def emit(self, event_type, data=None):
        self.event_bus.put((event_type, data))
        self._log(f"Event emitted: {event_type}")

    def _event_loop(self):
        while self.running:
            try:
                event, data = self.event_bus.get(timeout=0.1)
                self._dispatch(event, data)
            except queue.Empty:
                pass

    def _dispatch(self, event, data):
        self._log(f"Dispatching event: {event}")
        if event == "heartbeat":
            for agent in self.subagents:
                agent.tick()

        for mod in self.modules.values():
            handler = getattr(mod, "handle_event", None)
            if callable(handler):
                handler(event, data)

    def spawn_subagent(self, agent_cls, **kwargs):
        agent = agent_cls(self, **kwargs)
        self.subagents.append(agent)
        self._log(f"Spawned subagent: {agent}")
        return agent

    def _scheduler_loop(self):
        while self.running:
            self.emit("heartbeat")
            time.sleep(self.scheduler_interval)

    def quantum_execute(self, circuit):
        self._log("Quantum execution stub called.")
        return {"status": "ok", "result": "quantum_stub"}

    def snn_step(self, vector):
        return [x * 0.5 for x in vector]

    def rl_step(self, state):
        return "action_stub"

    def start(self):
        self.running = True
        self._log("Hyve VM / Aetherion Kernel booting...")
        self._log(f"Kernel ID: {self.kernel_id}")

        threading.Thread(target=self._event_loop, daemon=True).start()
        threading.Thread(target=self._scheduler_loop, daemon=True).start()
        self._log("Kernel online.")

    def stop(self):
        self.running = False
        self._log("Kernel shutting down...")
