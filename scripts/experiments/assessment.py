"""Read-only analysis. No role, execution ticket, environment or publishing authority."""
import json
from pathlib import Path
import hcl2


def contract(root):
    """Public HCL declarations. Keep expression structure, never evaluate an expression here."""
    root = Path(root)
    if list(root.glob("*.tf.json")) or any(root.glob("*override.tf")):
        raise ValueError("Review JSON or overrides separately")
    declarations = {}
    for path in sorted(root.glob("*.tf")):
        if path.is_symlink():
            raise ValueError("Indirect module file")
        with path.open() as source:
            parsed = hcl2.load(source)
        for kind in ("variable", "output"):
            for entry in parsed.get(kind, []):
                for name, attrs in entry.items():
                    key = f"{kind}.{name}"
                    if key in declarations:
                        raise ValueError("Duplicate declaration")
                    declarations[key] = attrs
    return declarations


def compare(before, after):
    changes = {}
    for name in sorted(before.keys() | after.keys()):
        if name not in after:
            change = ["removed"]
        elif name not in before:
            change = ["added"]
            if name.startswith("variable."):
                change.append("optional" if "default" in after[name] else "required")
        else:
            a, b = before[name], after[name]
            change = sorted(k for k in a.keys() | b.keys()
                            if k not in a or k not in b or json.dumps(a[k],sort_keys=True) != json.dumps(b[k],sort_keys=True))
        if change:
            changes[name] = change
    return changes


def unknown(value):
    if isinstance(value, dict):
        return any(map(unknown,value.values()))
    if isinstance(value, list):
        return any(map(unknown,value))
    return value is True


def changed(before, after, prefix=""):
    if isinstance(before,dict) and isinstance(after,dict):
        result = []
        for k in sorted(before.keys() | after.keys()):
            name = prefix + "." + k if prefix else k
            if k not in before or k not in after:
                result.append(name)
            else:
                result.extend(changed(before[k], after[k], name))
        return result
    return [] if type(before) is type(after) and before == after else [prefix]


ACTIONS = {("create",):"create", ("update",):"update", ("delete",):"delete", ("no-op",):"no-op",
           ("delete","create"):"replace", ("create","delete"):"replace"}


def observe(plan):
    """Terraform saved plan JSON only. Do not infer replacement from provider schema."""
    if (not str(plan.get("format_version","")).startswith("1.") or plan.get("complete") is not True
            or plan.get("errored") is not False or type(plan.get("applyable")) is not bool
            or not isinstance(plan.get("resource_changes"),list)
            or not isinstance(plan.get("output_changes"),dict)
            or any(plan.get(key) for key in ("resource_drift","deferred_changes","action_invocations"))):
        raise ValueError("incomplete or unsupported plan")
    if any(check.get("status") != "pass" for check in plan.get("checks", [])):
        raise ValueError("unresolved check")
    rows = {}
    for item in plan["resource_changes"]:
        address = item["address"]
        change = item["change"]
        if (address in rows or item["mode"] != "managed" or item.get("previous_address") or item.get("deposed")
                or change.get("importing") is not None or change.get("generated_config")):
            raise ValueError("ambiguous identity")
        operation = ACTIONS.get(tuple(change["actions"]), "unknown")
        before, after = change.get("before"), change.get("after")
        if operation in ("update","no-op") and not (isinstance(before,dict) and isinstance(after,dict)):
            raise ValueError("missing comparison")
        if operation == "no-op" and changed(before,after):
            raise ValueError("inconsistent no-op")
        paths = changed(before,after) if operation=="update" else []
        rows[address] = {"type":item["type"], "action":operation, "attributes":paths, "change":change}
    outputs = {}
    for name,c in plan["output_changes"].items():
        action = ACTIONS.get(tuple(c["actions"]), "unknown")
        if action not in {"no-op","create","update","delete"} or unknown(c.get("after_unknown")):
            raise ValueError("unresolved output")
        if action == "no-op" and changed(c.get("before"),c.get("after")):
            raise ValueError("inconsistent output")
        if action != "no-op":
            outputs[name] = action
    return rows, outputs


def assess(plan, inventory):
    """Assess an upgrade in an offline fixture against the trusted baseline inventory."""
    try:
        rows, outputs = observe(plan)
        counts = {op:sum(r["action"]==op for r in rows.values()) for op in ("create","update","replace","delete")}
        effects = {addr:row["attributes"] for addr,row in rows.items() if row["action"]!="no-op"}
        reasons = []
        decision = "COMPATIBLE"
        if not inventory or set(rows) != set(inventory):
            reasons.append("inventory")
        if counts["replace"] or counts["delete"]:
            decision = "BLOCK"
            reasons.append("critical destruction")
        for address,row in rows.items():
            c, op = row["change"], row["action"]
            if inventory.get(address) != row["type"] or row["type"] != "terraform_data" or op not in {"no-op","update"}:
                reasons.append("operation or resource")
                continue
            if not c["before"].get("id") or c["before"]["id"] != c["after"].get("id"):
                reasons.append("identity")
            pending = c.get("after_unknown",{})
            if not isinstance(pending,dict):
                raise ValueError("invalid unknown map")
            if op == "update" and row["type"] == "terraform_data":
                # A local terraform_data output is derived from its known input.
                pending = {k:v for k,v in pending.items() if k!="output"}
                fields = set(row["attributes"]) - {"output"}
                if not fields or not fields <= {"input.label","input.weight"}:
                    reasons.append("unreviewed attribute")
                data = c["after"]["input"]
                if (not isinstance(data.get("label"),str) or not data["label"].strip()
                        or type(data.get("weight")) is not int or not 1 <= data["weight"] <= 1000):
                    reasons.append("invalid input")
            elif op == "update":
                reasons.append("type requires separate policy")
            if unknown(pending):
                reasons.append("unknown values")
        if any(a in {"delete","update"} for a in outputs.values()):
            reasons.append("output contract")
        if plan["applyable"] != bool(sum(counts.values()) or outputs):
            reasons.append("inconsistent applyability")
        if reasons and decision != "BLOCK":
            decision = "REVIEW"
        return dict(decision=decision, counts=counts, attributes=effects, outputs=outputs, reasons=sorted(set(reasons)))
    except (KeyError, TypeError, ValueError, AttributeError):
        return dict(decision="REVIEW", counts=None, attributes=None, outputs=None, reasons=["incomplete evidence"])
