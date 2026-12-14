"""Pure state-transition rules shared by the API and automated tests."""

APPROVAL_TRANSITIONS = {
    "pending": {"approved", "rejected"},
    "approved": {"executing"},
    "executing": {"executed", "failed"},
    "rejected": set(),
    "executed": set(),
    "failed": set(),
    "cancelled": set(),
}


def approval_transition_allowed(current: str, target: str) -> bool:
    """Return whether an approval may move to the requested next state."""
    return target in APPROVAL_TRANSITIONS.get(current, set())


def task_state_is_terminal(status: str) -> bool:
    return status in {"done", "cancelled"}


MAX_AUTOMATIC_REPAIR_ATTEMPTS = 3

def retry_allowed(attempts: int, maximum: int = MAX_AUTOMATIC_REPAIR_ATTEMPTS) -> bool:
    """Bound automatic repair loops; negative counts and invalid limits fail closed."""
    return maximum > 0 and 0 <= attempts < maximum

def progress_counts(tasks) -> dict[str, int]:
    """Summarize task states without treating blocked/waiting work as completed."""
    statuses = [getattr(task, "status", "unknown") for task in tasks]
    return {
        "total": len(statuses),
        "todo": statuses.count("todo"),
        "in_progress": statuses.count("in_progress"),
        "awaiting_verification": statuses.count("awaiting_verification"),
        "blocked": statuses.count("blocked"),
        "done": statuses.count("done"),
        "cancelled": statuses.count("cancelled"),
    }


PROJECT_CONTROL_TRANSITIONS = {
    "planning": {"cancelled"},
    "assembled": {"working", "paused", "cancelled"},
    "working": {"paused", "cancelled", "completed", "waiting", "blocked"},
    "waiting": {"working", "paused", "cancelled"},
    "paused": {"waiting", "cancelled"},
    "blocked": {"cancelled"},
    "completed": set(),
    "cancelled": set(),
}

def project_transition_allowed(current: str, target: str) -> bool:
    """Fail-closed project lifecycle transitions for UI/API actions."""
    return target in PROJECT_CONTROL_TRANSITIONS.get(current, set())
