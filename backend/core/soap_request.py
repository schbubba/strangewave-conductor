from html import escape

class Element:
    def __init__(self, tag: str, value: str | None = None, *, attrs: dict[str, str] | None = None):
        self.tag = tag
        self.value = value
        self.attrs = attrs or {}
        self.children: list["Element"] = []

        if value is not None and self.children:
            raise ValueError("Element cannot have both value and children")


    def add(self, child: "Element") -> "Element":
        if self.value is not None:
            raise ValueError("Cannot add children to element with value")
        self.children.append(child)
        return self

    def _attr_string(self) -> str:
        if not self.attrs:
            return ""
        return " " + " ".join(f'{k}="{escape(str(v))}"' for k, v in self.attrs.items())

    def build_lines(self, indent: int = 0) -> list[str]:
        pad = " " * (indent * 4)
        attrs = self._attr_string()  # e.g., xmlns="..."

        # Leaf element with value
        if self.value is not None:
            return [f"{pad}<{self.tag}{attrs}>{escape(str(self.value))}</{self.tag}>"]

        # Parent element
        lines = [f"{pad}<{self.tag}{attrs}>"]
        for child in self.children:
            # Ensure child.build_lines returns list[str]
            lines.extend(child.build_lines(indent + 1))
        lines.append(f"{pad}</{self.tag}>")
        return lines


    def __str__(self) -> str:
        return "\n".join(self.build_lines())


class SoapRequest:
    def __init__(self):
        self.envelope = Envelope()

    def __str__(self) -> str:
        return '<?xml version="1.0"?>\n' + str(self.envelope)

class Envelope(Element):
    def __init__(self):
        super().__init__(
            "s:Envelope",
            attrs={
                "xmlns:s": "http://schemas.xmlsoap.org/soap/envelope/",
                "s:encodingStyle": "http://schemas.xmlsoap.org/soap/encoding/",
            }
        )
        self.body = Body()
        self.add(self.body)


class Body(Element):
    def __init__(self):
        super().__init__("s:Body")
        self._action: Action | None = None

    @property
    def action(self) -> "Action | None":
        return self._action

    @action.setter
    def action(self, value: "Action"):
        self.children.clear()
        self._action = value
        self.add(value)


class Action(Element):
    def __init__(self, action: str, service: str):
        self.action = action
        self.service = service

        super().__init__(
            f"u:{action}",
            attrs={"xmlns:u": service}
        )

    @property
    def headers(self) -> dict[str, str]:
        return {
            "SOAPAction": f"\"{self.service}#{self.action}\"",
            "Content-Type": "text/xml; charset=utf-8",
        }


