"""The must_include code check from episode 5."""


def passes(case, reply):
    return case["must_include"] in reply
