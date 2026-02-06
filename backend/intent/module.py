import json
from aiohttp import web
from backend.api.api_context import ApiContext

from backend.intent.intent_parsers import INTENT_PARSERS
from backend.api.response_status import Status

from backend.api.api_request import ApiRequest
from backend.base_service import BaseService

from backend.intent.intent_service import IntentService
from backend.intent.routes import setup_routes

class IntentModule(BaseService):
    def __init__(self, context: ApiContext, app: web.Application):
        super().__init__(context)
        self.app = app
        self.model_service = None 

    async def initialize(self):
        await setup_routes(self, self.context, self.app)
        if self.context.enable_intent:
            self.model_service = IntentService(self.context)
            self.services.append(self.model_service)
        
        return await super().initialize()

    async def shutdown(self):
        return await super().shutdown()

    async def handle_intent(self, request: ApiRequest):
        data = request.json_data

        device_uuid = request.device_uuid
        intent = request.intent
        args = data["parameters"]

        if intent == "parse_transcript" and self.context.enable_intent:
            text = args[0]
            is_command, confidence = self.context.semantic_router.is_command(text)
            if is_command:
                self.model_service.load_model('action_model')
            else:
                self.model_service.load_model('assistant_model')
            result, raw = self.model_service.predict_intent(text)

            intent_obj = json.loads(result)
            intent = intent_obj.get("intent")
            args = intent_obj.get("parameters", None)

        manager = await self.context.devices.get(device_uuid)
        result = await manager.execute_capability(intent, args)        

        if isinstance(result, dict) and result.get("protocol", None) == "soap":
            data["xml"] = result["xml"]

            parsed_data = None
            if intent in INTENT_PARSERS:
                try:
                    parsed_data = await INTENT_PARSERS[intent](self.context, **data)
                except Exception as e:
                    # Log error but still return raw XML
                    print(e)
                    pass
            
            result = parsed_data if parsed_data else {"xml": data["xml"]}
        return self._get_response(Status.SUCCESS, data=result)