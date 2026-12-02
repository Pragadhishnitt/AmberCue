"""Validate the v1 handoff without a running service. Dependency: jsonschema>=4.18."""

import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent


def load(filename):
    return json.loads((ROOT / filename).read_text(encoding="utf-8"))


def validate():
    api = load("openapi.v1.json")
    components = api["components"]
    schemas = components["schemas"]
    tools = load("mcp-tools.v1.json")["tools"]
    fixtures = load("examples.v1.json")
    frontend = (ROOT / "frontend-contract.md").read_text()
    client = (ROOT / "amber-api.d.ts").read_text()
    methods = re.findall(r"^  (\w+)\(", client, flags=re.MULTILINE)
    operation_ids = []
    for path, operations in api["paths"].items():
        expected_params = set(re.findall(r"{(\w+)}", path))
        for operation in operations.values():
            name = operation["operationId"]
            operation_ids.append(name)
            if f"| `{name}` |" not in frontend:
                raise ValueError(f"{name} is missing from the React route table")
            declared = {p["name"] for p in operation["parameters"] if p["in"] == "path" and p["required"]}
            if declared != expected_params:
                raise ValueError(f"Path parameters disagree for {name}")
    if len(set(operation_ids)) != len(operation_ids) or sorted(operation_ids) != sorted(methods):
        raise ValueError("OpenAPI operation IDs and client declarations disagree")

    for reference in re.findall(r'"\$ref":\s*"([^"]+)"', json.dumps(api)):
        if not reference.startswith("#/components/schemas/") or reference.rsplit("/", 1)[1] not in schemas:
            raise ValueError(f"Broken OpenAPI reference: {reference}")

    for schema in schemas.values():
        Draft202012Validator.check_schema(schema)

    check_format = FormatChecker()

    def validator(name):
        return Draft202012Validator(
            {"$ref": f"#/components/schemas/{name}", "components": components},
            format_checker=check_format,
        )

    examples = {}
    for fixture in fixtures:
        validator(fixture["schema"]).validate(fixture["value"])
        if fixture["case"] in examples:
            raise ValueError(f"Duplicate fixture: {fixture['case']}")
        examples[fixture["case"]] = fixture["value"]

    for tool in tools:
        for key, example_type in (("inputSchema", "input"), ("outputSchema", "output")):
            schema = tool[key]
            Draft202012Validator.check_schema(schema)
            Draft202012Validator(schema, format_checker=check_format).validate(
                examples[f"{tool['name']} {example_type}"]
            )

    invalid = [
        ("Resolution", {"decision": "edit_and_approve", "expected_version": 1, "evidence_revision": 7}),
        ("SourceRef", {"id": "s", "project_id": "p", "locator": {"kind": "pdf", "page": 0}}),
        ("ProjectChange", {"expected_version": 1, "auto_follow_ups_mode": "default"}),
        ("Forecast", {**examples["forecast_delivery output"], "confidence": 2}),
        ("PlannerInput", {**examples["plan_next_ask input"], "send": True}),
    ]
    for name, value in invalid:
        if validator(name).is_valid(value):
            raise ValueError(f"{name} accepted an invalid contract example")

    for markdown in ROOT.glob("*.md"):
        for href in re.findall(r"\]\(([^)]+)\)", markdown.read_text()):
            if "://" not in href and not (ROOT / href.split("#")[0]).is_file():
                raise ValueError(f"Broken local link in {markdown.name}: {href}")

    print(f"Passed: {len(operation_ids)} HTTP operations, {len(schemas)} models, "
          f"{len(tools)} MCP tools, {len(fixtures)} fixtures and {len(invalid)} invalid examples.")


if __name__ == "__main__":
    validate()
