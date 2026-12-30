# Checks the claim on screen: Pydantic turns "2" into 2 by default (lax mode), not in strict mode.
from pydantic import BaseModel, ConfigDict, ValidationError

class Item(BaseModel):
    qty: int

class StrictItem(BaseModel):
    model_config = ConfigDict(strict=True)
    qty: int

print(Item.model_validate({"qty": "2"}))
try:
    StrictItem.model_validate({"qty": "2"})
except ValidationError as e:
    print(e)
