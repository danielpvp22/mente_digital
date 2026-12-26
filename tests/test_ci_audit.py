"""scripts/ci_audit.py — o separador de tetos py3.10 (a parte PURA).

O `_auditar`/`main` falam com o subprocesso do pip-audit e só rodam no job
de security; o que precisa de rede de teste é a decisão: o que ignora, o
que reprova, e o portão se rearmar quando a versão resolvida sai do teto.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

caminho = Path(__file__).resolve().parent.parent / "scripts" / "ci_audit.py"
spec = importlib.util.spec_from_file_location("ci_audit", caminho)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

separar = mod.separar


def _v(nome: str, ver: str, vid: str = "CVE-X") -> dict:
    return {"name": nome, "version": ver, "id": vid, "fix_versions": ["9.9.9"]}


# --- o teto é EXATO: ignora só a versão documentada -------------------------

def test_versao_exata_do_teto_e_ignorada():
    reprovam, no_teto = separar([
        _v("filelock", "4.1.0"),
        _v("pillow", "12.3.0"),
        _v("soupsieve", "2.10"),
        _v("orjson", "3.13.0"),
    ])
    assert reprovam == []
    assert len(no_teto) == 4


def test_nome_de_metadata_varia_e_o_teto_nao ():
    # O nome que o pip-audit imprime pode vir em outra capitalização do que
    # o registry; a comparação é sem case.
    reprovam, no_teto = separar([_v("FileLock", "4.1.0"), _v("PILLOW", "12.3.0")])
    assert reprovam == []
    assert len(no_teto) == 2


# --- o portão se REARMA quando a versão sai do teto --------------------------

def test_versao_acima_do_teto_reprova():
    # Cenário: a base migrou para py>=3.11 (ou saiu backport) e o resolver
    # pegou versão corrigida — agora o gate COBRA dela de novo.
    reprovam, no_teto = separar([_v("filelock", "4.2.1"), _v("orjson", "3.13.0")])
    assert [v["name"] for v in reprovam] == ["filelock"]
    assert [v["name"] for v in no_teto] == ["orjson"]


def test_pacote_sem_teto_reprova():
    reprovam, no_teto = separar([_v("urllib3", "2.5.0"), _v("pillow", "12.3.0")])
    assert [v["name"] for v in reprovam] == ["urllib3"]
    assert [v["name"] for v in no_teto] == ["pillow"]


def test_misto_conta_cada_pilha():
    vulns = [
        _v("filelock", "4.1.0", "CVE-1"),
        _v("filelock", "4.1.0", "CVE-2"),
        _v("pillow", "12.3.0", "CVE-3"),
        _v("fastapi", "0.162.5", "CVE-4"),
    ]
    reprovam, no_teto = separar(vulns)
    assert len(no_teto) == 3
    assert len(reprovam) == 1
    assert reprovam[0]["id"] == "CVE-4"


def test_teto_de_verdade_no_script():
    # O contrato com o mundo: as quatro chaves são exatamente as deps que,
    # em 2026-12-26, não tinham correção aplicável em py3.10. Tirar/entrar
    # chave aqui exige re-medir (o docstring do módulo diz onde).
    assert mod.TECHOS_PY310 == {
        "filelock": "4.1.0",
        "pillow": "12.3.0",
        "soupsieve": "2.10",
        "orjson": "3.13.0",
    }
