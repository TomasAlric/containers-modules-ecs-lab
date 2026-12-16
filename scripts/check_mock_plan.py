"""Check verbose Terraform Test events for the two real wrapper plans with mocked providers."""
import json
import sys
from pathlib import Path

from bootstrap import require
from certify import check_capacity, check_cluster, verify_upstream

CLUSTER = "module.cluster.aws_ecs_cluster.this[0]"
CAPACITY = "module.cluster.aws_ecs_cluster_capacity_providers.this[0]"
WAIT = "module.cluster.time_sleep.this[0]"
NAME = "cp-ecs-lab-mock"
REGISTRY = "registry.terraform.io/hashicorp/"
EXPECTED = {"baseline": False, "spot_opt_in": True}


def check_plan(plan, spot):
    require(set(plan.get("provider_schemas", {})) == {REGISTRY + "aws", REGISTRY + "time"},
            "Providers inesperados nos contratos")
    resources = {}
    for row in plan.get("resource_changes", []):
        address = row["address"]
        require(row["mode"] == "managed" and address not in resources, "Plano ambíguo")
        change = row["change"]
        require(change["actions"] == ["create"] and change.get("before") is None,
                "O plano de instalação deve conter somente criações")
        require(row["provider_name"] == REGISTRY + ("time" if address == WAIT else "aws"),
                "Provider inesperado")
        resources[address] = change["after"]
    require(set(resources) == {CLUSTER, CAPACITY, WAIT}, "Inventário inesperado no mock")
    check_cluster(resources[CLUSTER], name=NAME)
    check_capacity(resources[CAPACITY], spot, name=NAME)
    require(resources[WAIT]["create_duration"] == "20s", "Espera do upstream divergente")


def main(path):
    verify_upstream(Path(__file__).resolve().parents[1], "cluster")
    seen = set()
    with path.open(encoding="utf-8") as events:
        for line in events:
            event = json.loads(line)
            if event.get("type") != "test_plan":
                continue
            name = event["@testrun"]
            if name == "invalid_name":
                require(not event["test_plan"].get("resource_changes"), "O nome inválido gerou ações")
                continue
            require(name in EXPECTED and name not in seen, "Plano inesperado ou repetido")
            check_plan(event["test_plan"], EXPECTED[name])
            print(f"PASS {name} · três recursos simulados, estratégia padrão FARGATE")
            seen.add(name)
    require(seen == EXPECTED.keys(), "Falta um plano obrigatório do wrapper")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
