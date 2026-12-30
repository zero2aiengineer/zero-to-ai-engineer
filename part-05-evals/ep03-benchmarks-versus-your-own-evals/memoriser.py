"""A toy memoriser, not a real model: it shows how a test that leaked
into training measures memory, not skill."""
# a toy memoriser, not a real model
TEST = {"What is 7 x 8?": "56",
        "Capital of France?": "Paris"}
NEW = {"Multiply 8 by 7.": "56",
       "France's capital city?": "Paris"}
seen = dict(TEST)   # the test leaked in
def memoriser(q):
    return seen.get(q, "no idea")
