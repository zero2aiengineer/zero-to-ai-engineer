from ask import DamageReport
from pydantic import ValidationError
try:
    DamageReport.model_validate_json('{"damage_type": "scuffed", "order_id": "1005"}')
except ValidationError as e:
    print(e)
