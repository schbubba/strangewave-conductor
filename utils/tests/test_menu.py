from pick import pick
from backend.intent.training.intent_generator import IntentGenerator
from backend.intent.training.mistral.intents import *
subclasses = IntentGenerator.__subclasses__()

def main():
    title = "Please select intents to train"
    menu_items = [f"{s.intent}: {s.tag}" if s.intent != s.tag else f"{s.intent}" for s in subclasses]
    
    selected = pick(menu_items, title, multiselect=True, min_selection_count=0)

    if selected:
        print(f"You selected: {selected}")
    else:
        print("No items selected.")

if __name__ == "__main__":
    main()