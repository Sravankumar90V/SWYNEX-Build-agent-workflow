"""Routing policy inferred only from the three route patterns in practice-data.csv."""

from typing import Dict, Tuple

# The role field is retained as context but does not change these routes:
# all three decisions appear across multiple roles in the supplied practice data.
ROUTES: Dict[Tuple[str, str], Dict[str, str]] = {
    ("password reset", "read ticket"): {
        "decision": "allow read",
        "reason": "Known practice route: password reset requests may read the mock ticket.",
    },
    ("billing question", "change plan"): {
        "decision": "require approval",
        "reason": "Known practice route: plan changes must enter the mock approval queue.",
    },
    ("unknown request", "delete account"): {
        "decision": "deny",
        "reason": "Known practice route: unknown account-deletion requests are denied.",
    },
}

UNSUPPORTED_ROUTE_DECISION = "deny"
