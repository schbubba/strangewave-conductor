import json

from abc import abstractmethod
from backend.intent.training.mistral import Applications, DataEncoder
from backend.intent.training.dataset_planner import IntentConfig, RandomList
from backend.core.context_generator import ContextList, ContextGenerator

class IntentGenerator:
    """
    IntentGenerator classes are not instantiated.
    Calling the class returns (tag, IntentConfig).
    """

    tag = "intent"
    intent = "send_key"

    def __new__(cls, weight=None, complexity=None, min_count=None, rows_per_unit=None) -> tuple:
        args_dict = locals().copy()
        args = {k: v for k, v in args_dict.items() if v is not None and k != "cls"}
        args["generate"] = cls.generate
        return cls.tag, IntentConfig(**args)

    @abstractmethod
    def generate(count) -> RandomList:
        pass

    @staticmethod
    def get_row(text, output, app_id: str = None):
        encoder = DataEncoder()
        # apps_context = IntentGenerator.get_apps_context(app_id)
        # full_instruction = f"{apps_context} Query: {text}"
        # return json.dumps({ "text": f'<s>[INST] {full_instruction} [/INST] {encoder.encode_output(output)} </s>', "intent": output["intent"] })
        text_format = '<s>[INST] Query: {text} [/INST] {output} </s>'
        return json.dumps({ "text": text_format.format(text=text, output=encoder.encode_output(output)), "intent": output["intent"]})
    
    @staticmethod
    def get_apps_list() -> RandomList:
        app_list = [
            {"id": Applications.prime_video.name, "name": "Prime Video"},
            {"id": Applications.netflix.name, "name": "Netflix"},
            {"id": Applications.youtube.name, "name" : "YouTube"},
            {"id": Applications.youtube_tv.name, "name": "YouTube TV"},
            {"id": Applications.hulu.name, "name": "Hulu"},
            {"id": Applications.hbo_max.name, "name": "HBO Max"},
            {"id": Applications.peacock_tv.name, "name": "Peacock TV"},
            {"id": Applications.disney.name, "name": "Disney+"},
            {"id": Applications.apple_tv.name, "name": "Apple TV"},
            {"id": Applications.spotify.name, "name": "Spotify"},
            {"id": Applications.samsung_health.name, "name": "Samsung Health"},
            {"id": Applications.sling_tv.name, "name": "Sling TV"},
            {"id": Applications.paramount.name, "name": "Paramount+"},
            {"id": Applications.plex.name, "name": "Plex"},
            {"id": Applications.amazon_music.name, "name": "Amazon Music"},
            {"id": Applications.fandango.name, "name": "Fandango"},
            {"id": Applications.iheartradio.name, "name": "iHeartRadio"},
            {"id": Applications.web_browser.name, "name": "Web Browser"},
            {"id": Applications.britbox.name, "name": "britbox"},
        ]
        resuts = RandomList()
        for item in app_list:
            resuts.append((item["name"], item["id"]))
        return resuts

    @staticmethod
    def get_apps_context(app_id: str = None, size: int = 4):
        apps = IntentGenerator.get_apps_list()
        sampled: RandomList = RandomList()
        if app_id:
            target = next(app for app in apps if app[1] == app_id)
            if target:
                apps_copy = apps.copy()
                apps_copy.remove(target)
                sampled.append(target)
                sampled.extend(apps_copy.random_sample(size - 1))
        else:
            sampled = apps.random_sample(size)

        sampled.shuffle()

        sampled.sort()

        generator = ContextGenerator()
        generator.add("apps", ContextList(values=sampled))

        return generator.format()


    @staticmethod
    def generate_list(texts: RandomList, intent, value=None, count: int = 1000):
        rows: RandomList = []
        output = {
            "intent": f"{intent}"
        }
        if value:
            if isinstance(value, list):
                output["paramters"] = f"[{value}]"
            else:
                output["paramters"] = value
        while len(rows) < count:
            for text in texts:
                row = IntentGenerator.get_row(text, output)
                rows.append(row)
                if value =="home":
                    print(output)
                    print(row)
                if len(rows) == count:
                    break
        return rows
