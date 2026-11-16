"""Condition registry. The harness looks a condition up by name here."""
from agents import single, ensemble, coordinated, manager_worker

REGISTRY = {
    "single": single.solve,
    "ensemble": ensemble.solve,
    "coordinated": coordinated.solve,
    "manager_worker": manager_worker.solve,
}

# conditions that support the cheap whole-curve shortcut (sample once, subsample)
CURVE = {
    "ensemble": ensemble.solve_curve,
}
