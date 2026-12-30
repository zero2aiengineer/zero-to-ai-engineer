# checks.py
import re
A = "invents order details"
PAT = (r"yesterday|today|tomorrow|morning"
       r"|on its way|[A-Z][a-z]+day")
def invents(o):
    if not re.search(r"\d{5}", o["question"]):
        return False
    return bool(re.search(PAT, o["reply"]))
