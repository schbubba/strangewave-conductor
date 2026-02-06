
from datetime import datetime
from simple_orm import Field, table, Entity

@table(name="clients")
class Client(Entity):
    id = Field(int, primary_key=True)
    client_uuid = Field(str, nullable=False)
    app_state = Field(str)
    created_at = Field(datetime, nullable=False)