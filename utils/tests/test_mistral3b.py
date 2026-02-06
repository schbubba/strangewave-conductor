from backend.intent.intent_service import IntentService

service = IntentService()

text = "mute the tv"
app_context = "Available apps: Prime Video (3201910019365), Netflix (3201907018807), YouTube (111299001912), YouTube TV (3201707014489), Hulu (3201601007625), HBO Max (3202301029760), Peacock TV (3202006020991), Disney+ (3201901017640), Apple TV (3201807016597), Spotify (3201606009684), Samsung Health (3201909019211), Sling TV (3201707014448), Paramount+ (3201710014981), Plex (3201512006963), Amazon Music (3201710014874), Fandango (111012010001), iHeartRadio (3201502001363)."
prompt = f"""<s>[INST] {app_context} Query: {text} [/INST]"""

results = service.predict_intent(prompt)