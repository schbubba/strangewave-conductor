from rapidfuzz import fuzz

class FuzzyMatchService:
    def __init__(self):
        self.command_keywords = [
            # Power
            "turn on", "turn off", "power on", "power off", "switch on", "switch off", 
            "shut down", "boot up",
            
            # Volume
            "volume", "louder", "quieter", "turn up", "turn down", "increase", "decrease",
            "raise", "lower", "max volume", "minimum volume",
            
            # Mute
            "mute", "unmute", "silence", "quiet",
            
            # Channel/Station
            "channel", "station", "change to", "go to", "switch to", "tune to",
            
            # Apps
            "open", "launch", "start", "load", "close", "exit", "quit", "stop",
            
            # Navigation (if you have directional controls)
            "up", "down", "left", "right", "select", "back", "home", "menu"
        ]


    def is_command(self, text, threshold=0.8):
        confidence = self.get_confidence(text)
        return confidence >= threshold, confidence
    
    def get_confidence(self, text):
        text_lower = text.lower()
        max_score = max(fuzz.partial_ratio(text_lower, kw) for kw in self.command_keywords)
        return max_score / 100.0