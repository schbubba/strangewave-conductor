class ContextFormat:
    def __init__(self, separator: str = "|"):
        self._format: str = "{name}{separator}{value}"
        self.separator: str = separator

    def format(self, item: tuple) -> str:
        args = {
            "name": item[0],
            "value": item[1],
            "separator": self.separator
        }
        return (
            self._format.format(**args)
            .lower()
            .replace(" ", "_")
            .replace("+", "")
            )

class ContextList:
    def __init__(self, separator: str = ",", format: ContextFormat | None = None, values: list[tuple] | None = None):
        self.separator = separator
        self._format = format or ContextFormat()
        self.values = values or []

    def add(self, item: tuple):
        self.values.append(item)

    def format(self) -> str:
        results = []
        for item in sorted(self.values, key=lambda x: x[0]):
            results.append(self._format.format(item))
        return f"[{self.separator.join(results)}]"


class ContextGenerator:
    def __init__(self):
        self.contexts: dict[str, ContextList] = {}

    def add(self, name: str, values: ContextList):
        self.contexts[name] = values

    def format(self):
        contexts = []
        context_format = "{name}:{list}"
        for name in sorted(self.contexts):
            context_list = self.contexts[name]
            context = context_format.format(name=name, list=context_list.format())
            contexts.append(context)
        return " ".join(contexts).strip()