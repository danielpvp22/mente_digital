"""O pip-audit do CI com o teto py3.10 DOCUMENTADO (não com uma lista de ids).

O banco de advisories é vivo: os MESMES pins que passavam em 14/08 reprovam
em 26/12 porque saíram CVEs novos contra deps cujas versões corrigidas
exigem py>=3.11 — e a produção é 3.10 (conda `llama-omni`; Docker
python3.10), que está EOL desde out/2026. Migrar a base é frente própria;
este script não a antecipa, só faz o portão dizer a verdade sobre ela.

Como funciona: roda o mesmo `pip-audit --skip-editable --format json` e
separa as vulnerabilidades em duas pilhas —

- TETO: a dep está EXATAMENTE na versão do teto documentado abaixo. Sem
  correção aplicável em py3.10; aceita, com o id impresso no log.
- REPROVA: qualquer outra coisa (dep nova, versão fora do teto, CVE novo
  em pacote sem teto). O portão se REARMA sozinho — quando a base migrar
  para py>=3.11 (ou um backport sair), as versões resolvidas mudam,
  saem do teto e o gate volta a cobrar tudo. Nada de lista de 94 ids para
  manutenção.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from typing import Dict, List, Tuple

#: Teto py3.10 — medido em 2026-12-26 com a resolução limpa do CI
#: (py3.10.22, requirements-ci.txt). Cada entrada é "pacote: última versão
#: que o py3.10 alcança"; a correção das CVEs exige MAIS que isso:
#:
#: - filelock 4.1.0: toda a linha seguinte (4.1.1+) exige py>=3.11.
#:   44 CVEs (batch CVE-2026-1129xx). Mãe: cachecontrol[filecache]
#:   (extra do próprio pip-audit — a ferramenta auditando a si mesma).
#: - pillow 12.3.0: 13.0.0 exige py>=3.11. 43 CVEs.
#: - soupsieve 2.10: 3.0.2+ exige py>=3.11.5. 3 CVEs. Mãe: beautifulsoup4.
#: - orjson 3.13.0: é a ÚLTIMA do mundo e o advisory diz "security" — não
#:   existe release corrigida em NENHUM python. 4 PYSECs (PYSEC-2026-4403/04/05/06).
#:   Mãe: langsmith 0.14.17 (`orjson>=3.9.14`), puxado pelo langchain-core
#:   1.7.7. Langsmith mais novo (0.18.x) migra para `meteorjson>=3.13.0`
#:   — reavaliar a cadeia quando ela permitir resolver.
TECHOS_PY310: Dict[str, str] = {
    "filelock": "4.1.0",
    "pillow": "12.3.0",
    "soupsieve": "2.10",
    "orjson": "3.13.0",
}


def separar(vulns: List[dict], techos: Dict[str, str] = TECHOS_PY310) -> Tuple[List[dict], List[dict]]:
    """Separa vulnerabilidades em (reprovam, no-teto). PURO/testável.

    Cada item de `vulns` é um dict com `name`, `version` e `id` (o chamador
    achata o JSON do pip-audit, que aninha por pacote). Ignora-se somente a
    vulnerabilidade cuja dep está EXATAMENTE na versão do teto — é a
    situação em que o py3.10 não tem correção a aplicar. Nome é comparado
    sem diferenciar maiúsculas (o nome de metadata varia entre instaladores).
    """
    reprovam: List[dict] = []
    no_teto: List[dict] = []
    for v in vulns:
        nome = str(v.get("name", "")).lower()
        versao = str(v.get("version", ""))
        if techos.get(nome) == versao:
            no_teto.append(v)
        else:
            reprovam.append(v)
    return reprovam, no_teto


def _auditar() -> List[dict]:
    """Roda o pip-audit do ambiente e achata o JSON em uma lista de vulns."""
    exe = shutil.which("pip-audit") or "pip-audit"
    r = subprocess.run(
        [exe, "--skip-editable", "--format", "json"],
        capture_output=True, text=True, timeout=600,
    )
    if r.returncode not in (0, 1):
        # 0 = limpo, 1 = achou vulns (ambos com JSON parseável); outro = erro.
        sys.stderr.write(r.stdout or "")
        sys.stderr.write(r.stderr or "")
        raise SystemExit(r.returncode or 2)
    dados = json.loads(r.stdout)
    vulns: List[dict] = []
    for dep in dados.get("dependencies", []):
        for v in dep.get("vulns", []):
            vulns.append({
                "name": dep.get("name", ""),
                "version": dep.get("version", ""),
                "id": v.get("id", ""),
                "fix_versions": v.get("fix_versions"),
            })
    return vulns


def main() -> int:
    reprovam, no_teto = separar(_auditar())
    for v in no_teto:
        print(f"[TETO py3.10] {v['name']} {v['version']}: {v['id']} "
              f"(fix: {v.get('fix_versions')}) — sem correcao para py3.10; "
              f"ver TECHOS_PY310 em scripts/ci_audit.py")
    if reprovam:
        for v in reprovam:
            print(f"[REPROVA] {v['name']} {v['version']}: {v['id']} "
                  f"(fix: {v.get('fix_versions')})")
        print(f"\npip-audit: {len(reprovam)} FORA do teto, "
              f"{len(no_teto)} no teto documentado.")
        return 1
    print(f"\npip-audit: 0 fora do teto "
          f"({len(no_teto)} ignoradas pelo teto py3.10 documentado).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
