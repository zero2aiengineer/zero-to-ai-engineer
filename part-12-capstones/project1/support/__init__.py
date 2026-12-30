"""Capstone 1: help-centre support assistant. Episode 1 = the plan, the checks and a keyword baseline.
Episode 2 modules (chunks, retrieve, guard, stub, assistant, api, build) are imported by name, so this
package still imports with only the episode 1 packages installed."""
from .pages import load_pages, public_pages, HELP
from .plan import load_evalset, targets, verify, load_risks, linked, tree
from .budget import tokens, page_tokens, budget
from .baseline import ask, HANDOFF
from .score import run, score, report
