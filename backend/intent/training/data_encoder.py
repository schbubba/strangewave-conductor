from enum import Enum
import json

class EncoderEnum:
    def __str__(self):
        return f"{self.__class__.__name__[0].lower()}{self.value}"
    
    @classmethod
    def from_str(cls, value: str):
        try:
            intent_str = value[1:]
            return Intents(int(intent_str))
        except:
            return Intents.none

class Intents(EncoderEnum, Enum):
    none = 0
    send_key = 10
    mute_on = 20
    mute_off = 21
    set_volume = 30
    launch_app = 40
    close_app = 41
    power_on = 50
    power_off = 51

class Applications(EncoderEnum, Enum):
    none = 0
    prime_video = 10
    netflix = 11
    youtube = 12
    youtube_tv = 13
    hulu = 14
    hbo_max = 15
    peacock_tv = 16
    disney = 17
    apple_tv = 18
    spotify = 19
    samsung_health = 20
    sling_tv = 21
    paramount = 22
    plex = 23
    amazon_music = 24
    fandango = 25
    iheartradio = 26
    web_browser = 27
    britbox = 28

class Keys(EncoderEnum, Enum):
    none = 0
    key0 = 1
    key1 = 2
    key2 = 3
    key3 = 4
    key4 = 5
    key5 = 6
    key6 = 7
    key7 = 8
    key8 = 9
    key9 = 10
    home = 11
    pause = 12
    play = 13
    enter = 14

class DataEncoder:
    PROPERTY_SEPERATOR = "|"
    
    def encode_output(self, output):
        intent_str = str(Intents[output["intent"]])
        parameters = output.get("parameters", None)
        if isinstance(parameters, str):
            return f"{intent_str}{self.PROPERTY_SEPERATOR}{self._check_enum(parameters)}"
        elif isinstance(parameters, list):
            # Encode each parameter (converts apps to tokens)
            encoded_params = [str(self._check_enum(p)) for p in parameters]
            return f"{intent_str}{self.PROPERTY_SEPERATOR}[{"+".join(encoded_params)}]"
        else:
            return f"{intent_str}"

    def _check_enum(self, value: str):
        result = value
        try:
            result = Applications[value]
            if result.value != 0:
                result = str(result)
        except KeyError:
            pass

        try:
            result = Keys[value]
            if result.value != 0:
                result = str(result)
        except KeyError:
            pass

        return result
    

    def decode_output(self, encoded):
        output = None
        if self.PROPERTY_SEPERATOR in encoded:
            parts = encoded.split(self.PROPERTY_SEPERATOR)
            intent = f"{Intents.from_str(parts[0]).name}"
            
            if parts[1] == "_" or parts[1] == "":
                parameters = []
            else:
                # Remove brackets before splitting
                params_str = parts[1].strip()
                if params_str.startswith('[') and params_str.endswith(']'):
                    params_str = params_str[1:-1]
                
                params = [p.strip() for p in params_str.split("+") if p.strip()]
                # Decode app tokens (a10 -> prime_video)
                parameters = [self._decode_param(p) for p in params]
            output = { "intent": intent, "parameters": parameters }
        else:
            output = { "intent": Intents.from_str(encoded).name }

        return json.dumps(output)


    def _decode_param(self, param: str):
        if param.startswith('a'):
            try:
                app_value = int(param[1:])
                return Applications(app_value).name
            except:
                return param
        if param.startswith('k'):
            try:
                key_value = int(param[1:])
                return Keys(key_value).name
            except:
                return param
        return param
