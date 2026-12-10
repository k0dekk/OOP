import json
import os
import queue
import socket
import threading

HOST = "127.0.0.1"
PORTS = {"lab6": 50610, "object2": 50611, "object3": 50612}


def find(name, timeout=0.3):
    try:
        with socket.create_connection((HOST, PORTS[name]), timeout=timeout):
            return True
    except OSError:
        return False


def post(name, msg, data=None, sender=""):
    packet = json.dumps({"from": sender, "msg": msg, "data": data}, ensure_ascii=False) + "\n"
    try:
        with socket.create_connection((HOST, PORTS[name]), timeout=1) as s:
            s.sendall(packet.encode("utf-8"))
        return True
    except OSError:
        return False


class Mailbox:
    def __init__(self, name):
        self.name = name
        self.queue = queue.Queue()
        self.srv = None

    def open(self):
        srv = socket.socket()
        if os.name != "nt":
            srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            srv.bind((HOST, PORTS[self.name]))
        except OSError:
            srv.close()
            return False
        srv.listen(5)
        self.srv = srv
        threading.Thread(target=self._serve, daemon=True).start()
        return True

    def _serve(self):
        while True:
            try:
                conn, _ = self.srv.accept()
            except OSError:
                return
            buf = b""
            with conn:
                conn.settimeout(1)
                try:
                    while not buf.endswith(b"\n"):
                        chunk = conn.recv(4096)
                        if not chunk:
                            break
                        buf += chunk
                except OSError:
                    pass
            if buf.strip():
                try:
                    self.queue.put(json.loads(buf.decode("utf-8")))
                except ValueError:
                    pass

    def attach(self, root, handler):
        def tick():
            while True:
                try:
                    item = self.queue.get_nowait()
                except queue.Empty:
                    break
                handler(item["from"], item["msg"], item["data"])
            root.after(50, tick)
        tick()

    def close(self):
        if self.srv:
            self.srv.close()
