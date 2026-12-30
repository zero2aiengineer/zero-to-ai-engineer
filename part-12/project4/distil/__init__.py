"""Capstone 4: distil Bookshop Helper's large-model router into a small local model.
Episode 10 (plan) modules are imported here. Episode 11 modules (students, serve, build) are imported by
name, so this package still imports with only the episode 10 packages installed.
All data made up. The large model is a local stub with hand-written example replies."""
from .data import LABELS, SETS, ROWS, UNIQ, norm, template, data_summary
from .tokens import count
from . import teacher, stub, replies
from .teacher import request, parse
from .cost import per_message, today, local, planned, bill
from .candidates import candidates
from .baseline import run_all, accuracy, wrong, teacher_vs_labels, tokens, save
from .plan import load, targets, check_fallback, linked, tree
