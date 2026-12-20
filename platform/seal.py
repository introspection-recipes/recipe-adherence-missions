"""Seal platform/ the way the control plane does for a session: parse the Recipe's
policies and mission judges, put the MCP tool rules on their edge host, and print the
session policy the egress reads. Pass another directory laid out the same, such as
platform-jev/, to seal it instead.

    uv run --project <introspection-cloud>/apps/controlplane-api python platform/seal.py > runs/session-policy.json
"""

import json
import sys
from pathlib import Path

from introspection_controlplane.services.recipe_policies import RecipePolicyParser
from introspection_controlplane.services.session_policy import SessionPolicyService

# A directory laid out as platform/ is (platform-jev/ for Jev's judges); this one by default.
HERE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent

contents = {str(p.relative_to(HERE)): p.read_text() for p in HERE.glob("*/*") if p.is_file()}
policies = RecipePolicyParser().parse(contents)
assert policies is not None
tools = [
    rule.model_dump(mode="json", exclude_none=True)
    for server_id, declared in policies.mcp_rules.items()
    for rule in SessionPolicyService.mcp_rules(server_id, declared)
]
print(json.dumps({
    "schema": policies.schema_text,
    "policies": policies.policies,
    "tools": tools,
    "principal": {"id": "guest"},
}, indent=2))
