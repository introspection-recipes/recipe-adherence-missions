"""Seal platform/ the way the control plane does for a session: parse the Recipe's
policies and mission judges, put the MCP routes on their edge host, and print the
session policy the egress reads.

    uv run --project <introspection-cloud>/apps/controlplane-api python platform/seal.py > runs/session-policy.json
"""

import json
from pathlib import Path

from introspection_controlplane.services.recipe_policies import RecipePolicyParser
from introspection_controlplane.services.session_policy import SessionPolicyService

HERE = Path(__file__).resolve().parent

contents = {str(p.relative_to(HERE)): p.read_text() for p in HERE.glob("*/*") if p.is_file()}
policies = RecipePolicyParser().parse(contents)
assert policies is not None
routes = [
    route.model_dump(mode="json", exclude_none=True)
    for server_id, declared in policies.mcp_routes.items()
    for route in SessionPolicyService.mcp_routes(server_id, declared)
]
print(json.dumps({
    "schema": policies.schema_text,
    "policies": policies.policies,
    "routes": routes,
    "principal": {"id": "guest"},
}, indent=2))
