from api_dto import api_dto, BaseDTO
from typing import Any

@api_dto
class Application(BaseDTO):
    id: str
    name: str
    locale: str
    icon_url: str

    @classmethod
    def load_config(cls, config: dict):
        if not config: return None

        obj = cls()
        obj.id = config.get('id')
        obj.name = config.get('name')
        obj.locale = config.get('locale')
        obj.icon_url = config.get('icon_url')

        return obj

@api_dto
class Option(BaseDTO):
    name: str
    client_id: str
    client_secret: str
    redirect_uri: str
    response_type: str
    window_options: str

    @classmethod
    def load_config(cls, config: dict):
        if not config: return None

        obj = cls()
        obj.name = config.get('name')
        obj.client_id = config.get('client_id')
        obj.client_secret = config.get('client_secret')
        obj.redirect_uri = config.get('redirect_uri')
        obj.response_type = config.get('response_type')
        obj.window_options = config.get('window_options')

        return obj

@api_dto
class EventIdentifier(BaseDTO):
    field: str
    value: str

    @classmethod
    def load_config(cls, config: dict):
        if not config: return None

        obj = cls()
        obj.field = config.get('field')
        obj.value = config.get('value')

        return obj

@api_dto
class DataExtraction(BaseDTO):
    type: str
    path: str
    target: str

    @classmethod
    def load_config(cls, config: dict):
        if not config: return None

        obj = cls()
        obj.type = config.get('type')
        obj.path = config.get('path')
        obj.target = config.get('target')

        return obj

@api_dto
class ResponseHandling(BaseDTO):
    content_type: str
    event_identifier: EventIdentifier
    data_extraction: DataExtraction

    @classmethod
    def load_config(cls, config: dict):
        if not config: return None

        obj = cls()
        obj.content_type = config.get('content_type')

        # Instantiate EventIdentifier object
        event_identifier_data = config.get('event_identifier')
        obj.event_identifier = EventIdentifier.load_config(event_identifier_data) if event_identifier_data else None

        # Instantiate DataExtraction object
        data_extraction_data = config.get('data_extraction')
        obj.data_extraction = DataExtraction.load_config(data_extraction_data) if data_extraction_data else None

        return obj

@api_dto
class AuthStep(BaseDTO):
    type: str
    action: str
    authorization_url: str
    token_url: str
    grant_type: str
    scope: str
    token_type: str
    refresh_enabled: bool
    token_storage_key: str
    state: str
    access_type: str
    resource_url: str
    logs_enabled: bool
    options: list[Option]
    payload: str
    expect_response: bool
    timeout: int
    response_handling: ResponseHandling

    @classmethod
    def load_config(cls, config: dict):
        if not config: return None

        obj = cls()
        obj.type = config.get('type')
        obj.action = config.get('action')
        obj.authorization_url = config.get('authorization_url')
        obj.token_url = config.get('token_url')
        obj.grant_type = config.get('grant_type')
        obj.scope = config.get('scope')
        obj.token_type = config.get('token_type')
        obj.refresh_enabled = config.get('refresh_enabled')
        obj.token_storage_key = config.get('token_storage_key')
        obj.state = config.get('state')
        obj.access_type = config.get('access_type')
        obj.resource_url = config.get('resource_url')
        obj.logs_enabled = config.get('logs_enabled')

        # Process options list
        obj.options = []
        options_list = config.get('options', [])
        if options_list:
            for option_wrapper in options_list:
                # Unwrap 'option:' key if it exists
                option_data = option_wrapper.get('option', option_wrapper) if isinstance(option_wrapper, dict) else option_wrapper
                obj.options.append(Option.load_config(option_data))
        obj.payload = config.get('payload')
        obj.expect_response = config.get('expect_response')
        obj.timeout = config.get('timeout')

        # Instantiate ResponseHandling object
        response_handling_data = config.get('response_handling')
        obj.response_handling = ResponseHandling.load_config(response_handling_data) if response_handling_data else None

        return obj

@api_dto
class Param(BaseDTO):
    name: str
    type: str
    default: Any | None
    is_capability_param: bool

    @classmethod
    def load_config(cls, config: dict):
        if not config: return None

        obj = cls()
        obj.name = config.get('name')
        obj.type = config.get('type')
        obj.default = config.get('default', None)
        obj.is_capability_param = config.get('is_capability_param')

        return obj

@api_dto
class Capability(BaseDTO):
    name: str
    command_template: str
    method: str
    params: list[Param]
    returns: Any | None

    @classmethod
    def load_config(cls, config: dict):
        if not config: return None

        obj = cls()
        obj.name = config.get('name')
        obj.command_template = config.get('command_template')
        obj.method = config.get('method')

        # Process params list
        obj.params = []
        params_list = config.get('params', [])
        if params_list:
            for param_wrapper in params_list:
                # Unwrap 'param:' key if it exists
                param_data = param_wrapper.get('param', param_wrapper) if isinstance(param_wrapper, dict) else param_wrapper
                obj.params.append(Param.load_config(param_data))
        obj.returns = config.get('returns', None)

        return obj

@api_dto
class Authentication(BaseDTO):
    type: str
    steps: list[AuthStep]
    capabilities: list[Capability]
    applications: list[Application]

    @classmethod
    def load_config(cls, config: dict):
        if not config: return None

        obj = cls()
        obj.type = config.get('type')

        # Process steps list
        obj.steps = []
        steps_list = config.get('steps', [])
        if steps_list:
            for step_wrapper in steps_list:
                # Unwrap 'auth_step:' key if it exists
                step_data = step_wrapper.get('auth_step', step_wrapper) if isinstance(step_wrapper, dict) else step_wrapper
                obj.steps.append(AuthStep.load_config(step_data))

        # Process capabilities list
        obj.capabilities = []
        capabilities_list = config.get('capabilities', [])
        if capabilities_list:
            for capability_wrapper in capabilities_list:
                # Unwrap 'capability:' key if it exists
                capability_data = capability_wrapper.get('capability', capability_wrapper) if isinstance(capability_wrapper, dict) else capability_wrapper
                obj.capabilities.append(Capability.load_config(capability_data))

        # Process applications list
        obj.applications = []
        applications_list = config.get('applications', [])
        if applications_list:
            for application_wrapper in applications_list:
                # Unwrap 'application:' key if it exists
                application_data = application_wrapper.get('application', application_wrapper) if isinstance(application_wrapper, dict) else application_wrapper
                obj.applications.append(Application.load_config(application_data))

        return obj

@api_dto
class Authorization(BaseDTO):
    scheme: str
    header: str

    @classmethod
    def load_config(cls, config: dict):
        if not config: return None

        obj = cls()
        obj.scheme = config.get('scheme')
        obj.header = config.get('header')

        return obj

@api_dto
class Connect(BaseDTO):
    steps: list[AuthStep]

    @classmethod
    def load_config(cls, config: dict):
        if not config: return None

        obj = cls()

        # Process steps list
        obj.steps = []
        steps_list = config.get('steps', [])
        if steps_list:
            for step_wrapper in steps_list:
                # Unwrap 'auth_step:' key if it exists
                step_data = step_wrapper.get('auth_step', step_wrapper) if isinstance(step_wrapper, dict) else step_wrapper
                obj.steps.append(AuthStep.load_config(step_data))

        return obj

@api_dto
class Match(BaseDTO):
    manufacturers: list[str]
    model_numbers: list[Any]
    device_types: list[str]
    service_types: list[str]
    service_ids: list[Any]

    @classmethod
    def load_config(cls, config: dict):
        if not config: return None

        obj = cls()
        obj.manufacturers = config.get('manufacturers', [])
        obj.model_numbers = config.get('model_numbers', [])
        obj.device_types = config.get('device_types', [])
        obj.service_types = config.get('service_types', [])
        obj.service_ids = config.get('service_ids', [])

        return obj

@api_dto
class Key(BaseDTO):
    name: str
    value: str

    @classmethod
    def load_config(cls, config: dict):
        if not config: return None

        obj = cls()
        obj.name = config.get('name')
        obj.value = config.get('value')

        return obj

@api_dto
class Interface(BaseDTO):
    uuid: str
    priority: int
    type: str
    name: str
    encoding: str
    protocol: str
    transport: str
    content_type: str
    service: Any | None
    integration_uuid: Any | None
    ignore_invalid_certificates: bool
    url: str
    authorization: Authorization
    authentication: Authentication
    capabilities: list[Capability]
    applications: list[Application]
    connect: Connect
    key_mappings: list[Key]

    @classmethod
    def load_config(cls, config: dict):
        if not config: return None

        obj = cls()
        obj.uuid = config.get('uuid')
        obj.priority = config.get('priority')
        obj.type = config.get('type')
        obj.name = config.get('name')
        obj.encoding = config.get('encoding')
        obj.protocol = config.get('protocol')
        obj.transport = config.get('transport')
        obj.content_type = config.get('content_type')
        obj.service = config.get('service', None)
        obj.integration_uuid = config.get('integration_uuid', None)
        obj.ignore_invalid_certificates = config.get('ignore_invalid_certificates')
        obj.url = config.get('url')

        # Instantiate Authorization object
        authorization_data = config.get('authorization')
        obj.authorization = Authorization.load_config(authorization_data) if authorization_data else None

        # Instantiate Authentication object
        authentication_data = config.get('authentication')
        obj.authentication = Authentication.load_config(authentication_data) if authentication_data else None

        # Process capabilities list
        obj.capabilities = []
        capabilities_list = config.get('capabilities', [])
        if capabilities_list:
            for capability_wrapper in capabilities_list:
                # Unwrap 'capability:' key if it exists
                capability_data = capability_wrapper.get('capability', capability_wrapper) if isinstance(capability_wrapper, dict) else capability_wrapper
                obj.capabilities.append(Capability.load_config(capability_data))

        # Process applications list
        obj.applications = []
        applications_list = config.get('applications', [])
        if applications_list:
            for application_wrapper in applications_list:
                # Unwrap 'application:' key if it exists
                application_data = application_wrapper.get('application', application_wrapper) if isinstance(application_wrapper, dict) else application_wrapper
                obj.applications.append(Application.load_config(application_data))

        # Instantiate Connect object
        connect_data = config.get('connect')
        obj.connect = Connect.load_config(connect_data) if connect_data else None

        # Process key_mappings list
        obj.key_mappings = []
        key_mappings_list = config.get('key_mappings', [])
        if key_mappings_list:
            for key_mapping_wrapper in key_mappings_list:
                # Unwrap 'key:' key if it exists
                key_mapping_data = key_mapping_wrapper.get('key', key_mapping_wrapper) if isinstance(key_mapping_wrapper, dict) else key_mapping_wrapper
                obj.key_mappings.append(Key.load_config(key_mapping_data))

        return obj

@api_dto
class Deviceconfig(BaseDTO):
    manufacturers: list[str]
    uuid: str
    version: str
    family: str
    type: str
    match: Match
    interface: Interface
    authentication: Authentication

    @classmethod
    def load_config(cls, config: dict):
        if not config: return None

        obj = cls()
        obj.manufacturers = config.get('manufacturers', [])
        obj.uuid = config.get('uuid')
        obj.version = config.get('version')
        obj.family = config.get('family')
        obj.type = config.get('type')

        # Instantiate Match object
        match_data = config.get('match')
        obj.match = Match.load_config(match_data) if match_data else None

        # Instantiate Interface object
        interface_data = config.get('interface')
        obj.interface = Interface.load_config(interface_data) if interface_data else None

        # Instantiate Authentication object
        authentication_data = config.get('authentication')
        obj.authentication = Authentication.load_config(authentication_data) if authentication_data else None

        return obj

