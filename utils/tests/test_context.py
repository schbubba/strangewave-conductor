from backend.intent.training.random_list import RandomList
from backend.core.context_generator import ContextFormat, ContextList, ContextGenerator

def get_apps_list() -> RandomList:
    app_list = [
        {"id": "3201910019365", "name": "Prime Video"},
        {"id": "3201907018807", "name": "Netflix"}
    ]
    resuts = RandomList()
    for item in app_list:
        resuts.append((item["name"], item["id"]))
    return resuts

def get_device():
    results = RandomList()
    results.append(("volume", 10))
    results.append(("power", 1))
    results.append(("mute", 1))
    return results

context_generator = ContextGenerator()
context_generator.add("apps", ContextList(values=get_apps_list()))
context_generator.add("device", ContextList(values=get_device()))
results = context_generator.format()

print(results)

