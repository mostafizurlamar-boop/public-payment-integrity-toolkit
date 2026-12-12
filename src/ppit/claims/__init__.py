"""Synthetic Healthcare Claims Test Generator."""

from ppit.claims.checks import CHECKS, load_claims, run_checks, scorecard
from ppit.claims.generator import SCENARIOS, SyntheticClaims, generate_claims, write_claims

DISCLAIMER = (
    "These claims are fictional. Finding the inserted scenarios shows that the software works on those "
    "scenarios. It does not show that the software detects real fraud, waste or abuse, and no conclusion "
    "about real patients, providers or programmes can be drawn from this data."
)

__all__ = [
    "CHECKS",
    "DISCLAIMER",
    "SCENARIOS",
    "SyntheticClaims",
    "generate_claims",
    "load_claims",
    "run_checks",
    "scorecard",
    "write_claims",
]
