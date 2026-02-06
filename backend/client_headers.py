from functools import wraps
from backend.api.api_request import ApiRequest

def client_headers(handler):
    """Decorator to require valid API key"""
    @wraps(handler)
    async def decorated_function(request):

        new_request = ApiRequest(request)
        await new_request.initialize()
        return await handler(new_request)
    
    return decorated_function
