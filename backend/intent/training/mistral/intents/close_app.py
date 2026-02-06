INTENT = "close_app"
SUB_INTENT = "app_id"

from train.intent_generator import IntentGenerator
from train.random_list import RandomList

class Generate(IntentGenerator):
    tag = "close_app"
    intent = INTENT

    def generate(count):
        rows: RandomList = RandomList()
        apps = IntentGenerator.get_apps_list()

        for app in apps:
            app_name = app[0]
            app_id = app[1]
            rows += Generate._generate(app_name, app_id, count)
        
        # rows.unique()
        rows.shuffle()
        return rows
    
    @staticmethod
    def _generate(app_name: str, app_id: str, count: int = 20) -> RandomList:
        rows = RandomList()
        texts = RandomList([
            f"close {app_name}",
            f"exit {app_name}",
            f"quit {app_name}",
            f"shut down {app_name}",
            f"turn off {app_name}",
            f"stop {app_name}",
            f"kill {app_name}",
            f"end {app_name}",
            f"close the {app_name} app",
            f"exit the {app_name} app",
            f"quit the {app_name} app",
            f"shut down the {app_name} app",
            f"close out of {app_name}",
            f"get out of {app_name}",
            f"leave {app_name}",
        ])

        output = {
            "intent": INTENT,
            "parameters": [app_id]
        }

        for _ in range(count):
            text = texts.random_item
            rows.append(IntentGenerator.get_row(text, output, app_id))
        
        return rows



