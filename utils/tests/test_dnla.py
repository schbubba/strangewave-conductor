
import requests
from backend.core.soap_request import Element, SoapRequest, Action
from backend.dto.dnla_browse_response import Envelope, DIDLLite, Container

url = "http://192.168.1.63:5001/dev/28b07262-22ce-47d3-aec0-61ac767be247/svc/upnp-org/ContentDirectory/action"
service = "urn:schemas-upnp-org:service:ContentDirectory:1"
action = "Browse"

request = SoapRequest()
request.envelope.body.action = Action(action, service)
request.envelope.body.action.add(Element("ObjectID", 130))
request.envelope.body.action.add(Element("BrowseFlag", "BrowseDirectChildren"))
request.envelope.body.action.add(Element("Filter", "*"))
request.envelope.body.action.add(Element("StartingIndex", 0))
request.envelope.body.action.add(Element("RequestedCount", 50))
request.envelope.body.action.add(Element("SortCriteria", ""))


headers = request.envelope.body.action.headers
response = requests.post(url=url, headers=headers, data=str(request))
# print(headers)
# print(request)
# print(f"Status code: {response.status_code}")

# print(response.text)

import pyperclip
# pyperclip.copy(response.text)

envelope = Envelope.from_xml(response.text)
did_lite = DIDLLite.from_xml(envelope.body.browse_response.result)
container: Container
for container in did_lite.container:
    print(f"{container.id}: {container.title}")
