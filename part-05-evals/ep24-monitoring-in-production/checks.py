import re
ABROAD = re.compile(r"France|Germany|Spain|Ireland")
STATUS = re.compile(r"dispatched (today|yesterday)"
                    r"|arrives (today|tomorrow)")
def short(q, r):        # policy: under 120 words
    return len(r.split()) < 120
def right_days(q, r):   # abroad is 7-14 days
    return not (ABROAD.search(q)
                and "3-5 working days" in r)
def no_status(q, r):    # never invent order details
    return STATUS.search(r) is None
CHECKS = [short, right_days, no_status]
def failed(t):
    return [c.__name__ for c in CHECKS
            if not c(t["question"], t["reply"])]
