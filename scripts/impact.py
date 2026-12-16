"""Read-only PR summary after contracts.sh has verified this attempt's mock plans."""
import json
import re
import subprocess
import sys
from pathlib import Path
from xml.etree.ElementTree import ParseError

from check_junit import validate
from check_mock_plan import CLUSTER, EXPECTED, check_plan


def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.DEVNULL)


def root_files(ref):
    names = git("ls-tree", "-z", "--name-only", ref).decode().split("\0")
    return {name: git("show", f"{ref}:{name}") for name in names
            if name.endswith((".tf", ".tf.json", ".tfvars", ".tfvars.json", ".terraform.lock.hcl"))}


def compare(before, after, product):
    # Deliberately recognize one literal edit only. No heuristic HCL parser.
    if set(after) != {"main.tf", "versions.tf", ".terraform.lock.hcl"}:
        return None
    if not before and product is None:
        return "Primeira instalação do wrapper. Revisar o nome do cluster e a opção Spot."
    if before == after:
        return "HCL e lockfile da raiz inalterados. Revisar as demais mudanças do PR."
    old = b'tags = merge(var.tags, { ManagedBy = "ContainersProductsLab", LabRun = var.name })'
    new = old[:-3] + b', Product = "Containers Products" })'
    original = before.get("main.tf", b"")
    if (product == "Containers Products" and original.count(old) == 1 and
            after == {**before, "main.tf": original.replace(old, new)}):
        return ("O wrapper passou a definir `tags.Product`. Inputs e outputs declarados permanecem iguais. "
                "Confirmar se a tag deve prevalecer sobre valores definidos pelo consumidor.")
    return None


def evidence(events, junit):
    count = validate("wrapper", junit)
    observed = {}
    for line in events:
        event = json.loads(line)
        if event.get("type") != "test_plan" or event.get("@testrun") not in EXPECTED:
            continue
        name, plan = event["@testrun"], event["test_plan"]
        if name in observed:
            raise ValueError("Repeated plan")
        check_plan(plan, EXPECTED[name])
        cluster = next(row for row in plan["resource_changes"] if row["address"] == CLUSTER)
        observed[name] = cluster["change"]["after"]["tags"].get("Product")
    if observed.keys() != EXPECTED.keys() or len(set(observed.values())) != 1:
        raise ValueError("Missing or inconsistent plans")
    return count, observed["baseline"]


def summary(events, junit, base):
    title = "### Impacto para o consumidor"
    try:
        count, product = evidence(events, junit)
    except (ValueError, KeyError, OSError, StopIteration, TypeError, SystemExit, ParseError):
        return title + "\n\nEvidência incompleta. Conferir os contratos e os planos simulados."
    change = None
    if re.fullmatch("[0-9a-f]{40}", base):
        try:
            change = compare(root_files(base), root_files("HEAD"), product)
        except (subprocess.CalledProcessError, UnicodeError):
            pass
    return "\n\n".join([
        title,
        change or "Impacto contratual desconhecido. Revisar a diferença do HCL com a base.",
        f"**SIMULATED** · {count} contratos do wrapper. Cada instalação simulada prevê três criações "
        "(cluster, associação e espera). Padrão FARGATE. O opt-in associa FARGATE_SPOT e mantém a estratégia.",
        "Upgrade real, substituições, continuidade, cleanup AWS e versão futura ainda sem evidência neste CI.",
    ])


if __name__ == "__main__":
    with Path(sys.argv[1]).open(encoding="utf-8") as stream:
        print(summary(stream, Path(sys.argv[2]), sys.argv[3]))
