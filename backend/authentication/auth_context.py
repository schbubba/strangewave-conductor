

class AuthContext:
    def __init__(self):
        self.tokens = {}
        self.headers = {}
        self.cookies = {}
        self.data = {}

    def set(self, key, value):
        self.data[key] = value

    def get(self, key, default=None):
        return self.data.get(key, default)