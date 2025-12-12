class BaseSubagent:
    def __init__(self, kernel, name="Subagent"):
        self.kernel = kernel
        self.name = name
        self.counter = 0

    def tick(self):
        self.counter += 1
        if self.counter % 10 == 0:
            print(f"[{self.name}] heartbeat {self.counter}")

    def __repr__(self):
        return f"<{self.name}>"
