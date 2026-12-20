"""Seal the Recipe's policies/ and judges/ the way the control plane does for a session:
parse them, put the MCP tool rules on their edge host, and print the session policy the
egress reads. Pass another directory laid out the same to seal it instead.

    uv run --project <introspection-cloud>/apps/controlplane-api python scripts/seal.py > runs/session-policy.json
"""

import json
import sys
from pathlib import Path

from introspection_controlplane.services.recipe_policies import RecipePolicyParser
from introspection_controlplane.services.session_policy import SessionPolicyService

HERE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent

contents = {
    str(p.relative_to(HERE)): p.read_text()
    for folder in ("policies", "judges")
    for p in (HERE / folder).glob("*")
    if p.is_file()
}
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
