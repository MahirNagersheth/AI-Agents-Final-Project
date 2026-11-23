"""Condition registry. The harness looks a condition up by name here."""
from agents import single, ensemble, coordinated, manager_worker

REGISTRY = {
    "single": single.solve,
    "ensemble": ensemble.solve,
    "coordinated": coordinated.solve,
    "manager_worker": manager_worker.solve,
}

# No condition uses a sample-once/subsample shortcut for the PRIMARY sweep:
# that would break the fixed-budget match (see agents/ensemble.py). Each
# (condition, n, seed) cell is run at the full matched budget by the harness.
# ensemble.solve_fixed_per_sample() exists for a separately labeled secondary
# analysis and is invoked explicitly, not through this registry.
CURVE = {}
