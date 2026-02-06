from typing import Optional
from api_dto import api_dto, BaseDTO

@api_dto
class Argument(BaseDTO):
    name: str
    direction: str #Direction
    related_state_variable: str

@api_dto
class ArgumentList(BaseDTO):
    argument: list[Argument]

@api_dto
class Action(BaseDTO):
    name: str
    argument_list: ArgumentList

@api_dto
class AllowedValueList(BaseDTO):
    allowed_value: list[str]

@api_dto
class AllowedValueRange(BaseDTO):
    minimum: int
    maximum: int
    step: int

@api_dto
class StateVariable(BaseDTO):
    name: str
    data_type: str
    send_events: str
    default_value: str
    allowed_value_list: AllowedValueList
    allowed_value_range: AllowedValueRange

@api_dto
class ServiceStateTable(BaseDTO):
    state_variable: list[StateVariable]

@api_dto
class SpecVersion(BaseDTO):
    major: int
    minor: int

@api_dto
class ActionList(BaseDTO):
    action: list[Action]

@api_dto
class ServiceDescription(BaseDTO):
    spec_version: SpecVersion
    action_list: ActionList
    service_state_table: ServiceStateTable

