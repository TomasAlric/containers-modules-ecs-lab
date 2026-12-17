"""Offline ECS interpretation only. Never returns authorization for an apply."""
from assessment import observe, unknown
from boundaries import certify as ecs, require


def assess_ecs(plan):
    try:
        rows, outputs = observe(plan)
        require(rows.keys()==ecs.MANAGED, "inventory")
        counts = {op:sum(r["action"]==op for r in rows.values()) for op in ("create","update","replace","delete")}
        attributes = {a:r["attributes"] for a,r in rows.items() if r["action"]!="no-op"}
        result = dict(counts=counts, attributes=attributes, outputs=outputs)
        if counts["delete"] or counts["replace"]:
            return dict(result,decision="BLOCK")
        require(plan["applyable"]==bool(sum(counts.values()) or outputs), "applyability")
        for address,row in rows.items():
            change = row["change"]
            before, after = change["before"], change["after"]
            require(row["type"]==address.split(".")[-2] and row["action"] in {"update","no-op"}, "operation")
            require(not unknown(change.get("after_unknown")), "unknown attributes")
            for values in [before,after]:
                ecs.check_identity(address, values)
                require(values.get("region") in (None,ecs.REGION), "region")
            require(before["id"]==after["id"], "identity")
            if address==ecs.CLUSTER:
                ecs.check_cluster(before)
                ecs.check_cluster(after)
                if row["action"]=="update":
                    require(before["tags"]==ecs.owner_tags(ecs.NAME) and after["tags"]==
                            {**before["tags"],"Product":ecs.PRODUCT}, "product")
                    require(all(k.split(".")[0] in ("tags","tags_all") for k in row["attributes"]), "tag scope")
                    for value in (before,after):
                        require(value.get("tags_all") in (None,{},value["tags"]), "derived tags")
            elif address==ecs.CAPACITY:
                if row["action"]=="update":
                    ecs.check_capacity(before,False)
                    ecs.check_capacity(after,True)
                    require(row["attributes"]==["capacity_providers"], "capacity scope")
                else:
                    ecs.check_capacity(after,False)
            else:
                require(row["action"]=="no-op" and after["create_duration"]=="20s", "wait")
        for key,op in outputs.items():
            c = plan["output_changes"][key]
            require(not c.get("after_sensitive"),"sensitive output")
            if key=="associated_providers" and ecs.CAPACITY in attributes:
                require(op=="update" and c["before"]==["FARGATE"] and
                        sorted(c["after"])==["FARGATE","FARGATE_SPOT"],"association")
            else:
                require(op=="create" and c.get("before") is None and key not in {"associated_providers","cluster_arn"},
                        "existing output")
        return dict(result,decision="COMPATIBLE")
    except (KeyError,ValueError,TypeError,AttributeError,SystemExit):
        return dict(decision="REVIEW", counts=None, attributes=None, outputs=None)
