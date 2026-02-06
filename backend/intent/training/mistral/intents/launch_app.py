INTENT = "launch_app"
SUB_INTENT = "app_id"

from train.intent_generator import IntentGenerator
from train.random_list import RandomList

class Generate(IntentGenerator):
    tag = "launch_app"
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
            f"open {app_name}",
            f"launch {app_name}",
            f"start {app_name}",
            f"go to {app_name}",
            f"watch {app_name}",
            f"play {app_name}",
            f"bring up {app_name}",
            f"run {app_name}",
            f"show {app_name}",
            f"open the {app_name} app",
        ])

        output = {
            "intent": INTENT,
            "parameters": [app_id]
        }

        for _ in range(count):
            text = texts.random_item
            rows.append(IntentGenerator.get_row(text, output, app_id))
        
        return rows

