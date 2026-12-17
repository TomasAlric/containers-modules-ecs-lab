# Contrato de chaves de tags do ECS

O wrapper rejeita chaves com comprimento zero. Chaves compostas apenas por espaços e valores vazios continuam aceitos pelo contrato Terraform. O ensaio compara os valores encaminhados ao plano simulado. A [API do ECS](https://docs.aws.amazon.com/AmazonECS/latest/APIReference/API_Tag.html) define comprimento mínimo de um caractere para a chave.

## Testar a candidata exata

A partir da raiz, use Terraform 1.17.3 e as [dependências fixadas](../../scripts/experiments/requirements.txt) em um ambiente virtual. Defina `REV` com o SHA completo da candidata. O script copia o HCL a partir de Git e simula os providers AWS e Time sem backend.

```bash
export REV
env -i PATH="$PATH" CHECKPOINT_DISABLE=1 AWS_EC2_METADATA_DISABLED=true \
  terraform init -backend=false -input=false -lockfile=readonly
python3 -B - <<'PY'
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, "scripts/experiments")
from boundaries import RUN, TAG_CASES, require, test_revision

rev = subprocess.check_output(
    ["git", "rev-parse", "--verify", os.environ["REV"] + "^{commit}"], text=True
).strip()

def wrapper(revision):
    return subprocess.check_output(["git", "show", revision + ":main.tf"])

original = wrapper(RUN)
condition = b"length(trimspace(key)) > 0"
message = "A chave da tag não pode ser vazia ou conter apenas espaços.".encode()
require(original.count(condition) == 1 and original.count(message) == 1, "Revisão histórica inesperada")
expected = original.replace(condition, b"length(key) > 0").replace(
    message, "A chave da tag não pode ser vazia.".encode()
)
require(wrapper(rev) == expected, "O wrapper candidato difere da alteração revisada")
rows = {
    name: ({} if tags is None else {"tags": tags}, "tags" if name == "empty_key" else None)
    for name, tags in TAG_CASES.items()
}
rows["mixed_empty"] = ({"tags": {"Example": "ok", "": "x"}}, "tags")
with tempfile.TemporaryDirectory() as scratch:
    test_revision(Path(scratch), "candidate_tags", rev, rows)
PY
```

Os oito casos verificam tags omitidas, mapa vazio, tags válidas, valor vazio permitido, chave composta apenas por espaços, mapa misto com espaços, chave vazia e mapa misto com chave vazia. O verificador exige os casos exatos no JUnit e confere as tags no plano dos casos aceitos.
