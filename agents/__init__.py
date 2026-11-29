"""Condition registry. The harness looks a condition up by name here."""
from agents import single, ensemble, coordinated, manager_worker, independent_revision

from functools import partial
from agents import reviewed

REGISTRY = {
    **{name: partial(reviewed.solve, condition=name) for name in reviewed.STAGES},
    "single": single.solve,
    "ensemble": ensemble.solve,
    "coordinated": coordinated.solve,
    "independent_revision": independent_revision.solve,
    "manager_worker": manager_worker.solve,
}

# No condition uses a sample-once/subsample shortcut for the PRIMARY sweep:
# that would break the fixed-budget match (see agents/ensemble.py). Each
# (condition, n, seed) cell is run at the full matched budget by the harness.
# Fixed-per-sample secondary studies are not part of this managed registry.
CURVE = {}
