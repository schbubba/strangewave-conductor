from backend.core.websocket_client import WebSocketClient

class WebSocketClientManager:
    _instance = None

    def __new__(cls):
        if not cls._instance:
            cls._instance = super().__new__(cls)
            cls._instance._clients = {}
        return cls._instance

    def get_client(self, interface_uuid, **kwargs):
        client = self._clients.get(interface_uuid)
        if not client:
            client = WebSocketClient(interface_uuid, **kwargs)
            self._clients[interface_uuid] = client
        return client
