"""A made-up severity scale for Bookshop Helper. The SRE book chapters do
not define one; teams write their own."""
SCALE = {
    "SEV1": "down, or money/data lost, many",
    "SEV2": "wrong answers people act on",
    "SEV3": "minor; no customer harm",
}


def severity(down, money_or_data, customers_hit):
    if down or (money_or_data and customers_hit > 100):
        return "SEV1"
    if money_or_data or customers_hit > 0:
        return "SEV2"
    return "SEV3"


def is_incident(second_team, customers_see_it, unsolved_after_1h):
    """The three questions in the SRE book, 'Managing Incidents'."""
    return second_team or customers_see_it or unsolved_after_1h
