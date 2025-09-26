from __future__ import print_function


class Signal:
    def __init__(self):
        self.connected = set()

    def connect(self, callback):
        self.connected.add(callback)

    def disconnect(self, callback):
        self.connected.remove(callback)

    def emit(self):
        for callback in self.connected:
            callback()
