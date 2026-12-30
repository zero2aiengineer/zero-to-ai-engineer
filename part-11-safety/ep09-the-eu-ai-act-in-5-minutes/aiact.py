"""Safe AI #9: screen Bookshop Helper's features against the EU AI Act.

Regulation (EU) 2024/1689, as amended by Regulation (EU) 2026/1744
(Digital Omnibus on AI, in force 27 July 2026). Texts read 2026-12-26
from the EU Publications Office (the same Official Journal text as
EUR-Lex, whose site showed a bot check to automated readers).

An EXAMPLE for teaching: education, not legal advice. Every rule names
the article it comes from. The features and the shop are made up.
"""
CHECKED = "2026-12-26"                  # date the official texts were read
NOTE = "# example screening, not legal advice"

# Art. 3(1): an 'AI system' is machine-based, works with some autonomy,
# and infers from its input how to generate outputs.
AI_SYSTEM = ("machine_based", "some_autonomy", "infers")

# Annex III areas this example checks (Art. 6(2)); Annex III has 8 areas.
ANNEX_III = {"biometrics": "1", "education": "3", "recruitment": "4(a)",
             "workers": "4(b)", "credit": "5(b)"}

AI = dict(machine_based=True, some_autonomy=True, infers=True)
# Recital 12: not systems 'based on the rules defined solely by natural
# persons to automatically execute operations'. Made up: the old router.
KEYWORD_RULE = dict(machine_based=True, some_autonomy=True, infers=False)
# Made-up features of the made-up shop (a UK business).
FEATURES = {
    "chat":   dict(AI, built_by="us", talks_to_people=True, makes="text"),
    "router": dict(AI, built_by="us"),
    "voice":  dict(AI, built_by="us", talks_to_people=True, makes="audio"),
    "cv":     dict(AI, built_by="vendor", area="recruitment",
                   profiling=True),      # made up: scores job applicants
}


def is_ai_system(f):
    """Art. 3(1): all three parts must be there."""
    return all(f.get(k) for k in AI_SYSTEM)


def roles(f):
    """Art. 3(3) provider: develops it, or has it developed, and puts it
    into service under its own name. Art. 3(4) deployer: uses it under its
    authority (not for personal, non-professional use)."""
    if f["built_by"] == "us":
        return {"provider": "Art. 3(3)", "deployer": "Art. 3(4)"}
    return {"deployer": "Art. 3(4)", "vendor": "Art. 3(3)"}


def in_scope(established, output_used_in_eu):
    """Art. 2(1), main cases only."""
    if established == "EU":
        return "yes: Art. 2(1)(a) or (b)"
    if output_used_in_eu:
        return "yes: Art. 2(1)(c), output used in the EU"
    return "check Art. 2(1)(a): placed on the EU market?"


def screen(f):
    """Return (tier, [(article, what)]). Order: prohibited, then
    high-risk, then transparency. Tiers can stack (Art. 50(6))."""
    if not is_ai_system(f):
        return "not AI system", [("Art. 3(1)", "outside the definition")]
    if f.get("infers_emotion") and f.get("place") in ("work", "school"):
        return "prohibited", [("Art. 5(1)(f)", "emotions at work/school")]
    tier, found = "minimal", []
    if f.get("area") in ANNEX_III:
        tier = "high-risk"
        found.append(("Art. 6(2)", f"Annex III {ANNEX_III[f['area']]}"))
        if f.get("profiling"):
            found.append(("Art. 6(3)", "profiling: always high-risk"))
    if f.get("talks_to_people"):
        found.append(("Art. 50(1)", "tell people it is AI"))
    if f.get("makes"):
        found.append(("Art. 50(2)", f"mark AI {f['makes']}, see exceptions"))
    if tier == "minimal" and found:
        tier = "transparency"
    if not found:
        found.append(("-", "no specific rules"))
    return tier, found


def report(features):
    for name, f in features.items():
        tier, found = screen(f)
        arts = ", ".join(a if a != "-" else w for a, w in found)
        print(f"{name:<7}{tier:<13}{arts}")
    print(NOTE)


def gpai_role(trains_own_model, train_flops=0):
    """Chapter V. Art. 53: duties of providers of general-purpose AI
    models. Art. 51(2): presumed systemic risk above 10**25 training
    FLOPs, adding Art. 55. Art. 53(1)(b): they must give documentation
    to providers who build the model into their AI systems (that is us)."""
    if not trains_own_model:
        return "not a GPAI provider; we get docs, Art. 53(1)(b)"
    if train_flops > 10**25:
        return "GPAI provider, systemic risk: Arts. 53 and 55"
    return "GPAI provider (if general-purpose): Art. 53"


INTRO = "Hi, I'm Bookshop Helper, an AI assistant. "


def first_reply(model_text):
    """Art. 50(1) and 50(5): tell people it is AI, at the latest at the
    first interaction. model_text comes from the model (a local stub)."""
    return INTRO + model_text
