"""Parte 3 (perfil por dono) e Parte 4 (VectorStore.dump_escopo)."""
import pytest

from mente_digital import identidade, rag
from mente_digital.state import AppContext


class _FakeColecao:
    def __init__(self, docs):
        self._docs = list(docs)  # list of (doc, metadata)

    def get(self, include, limit=None, offset=0):
        parte = self._docs[offset: offset + limit] if limit else self._docs[offset:]
        return {
            "documents": [d for d, _ in parte],
            "metadatas": [m for _, m in parte],
        }


def _vs_com(acervo, pessoais=None):
    vs = rag.VectorStore.__new__(rag.VectorStore)
    vs._store = _FakeColecao(acervo)
    if pessoais:
        vs.__dict__["_cache_pessoais"] = {k: _FakeColecao(v) for k, v in pessoais.items()}
    return vs


def _ligar_multiusuario(monkeypatch, ligado):
    monkeypatch.setattr(rag.settings, "multiusuario_habilitado", ligado)


# --- Parte 3 ---------------------------------------------------------------

def test_multiusuario_desligado_usa_o_cache_unico(monkeypatch):
    _ligar_multiusuario(monkeypatch, False)
    ctx = AppContext(rag.settings)
    ctx.perfil_conversa = "curtas e diretas"
    assert ctx.perfil_do_dono() == "curtas e diretas"


def test_multiusuario_intercalado_cada_dono_recebe_o_proprio(monkeypatch):
    _ligar_multiusuario(monkeypatch, True)
    ctx = AppContext(rag.settings)
    ctx.perfil_conversa = "do dono do boot"  # cache de um sÃ³: nÃ£o pode vazar
    ctx.definir_perfil_do_dono("ana", "curtas e diretas")
    ctx.definir_perfil_do_dono("bia", "longas e detalhadas")
    with identidade.usar_dono("ana"):
        assert ctx.perfil_do_dono() == "curtas e diretas"
    with identidade.usar_dono("bia"):
        assert ctx.perfil_do_dono() == "longas e detalhadas"
    with identidade.usar_dono("ana"):
        assert ctx.perfil_do_dono() == "curtas e diretas"
    with identidade.usar_dono("carol"):  # sem perfil ainda: None, nunca o de outra
        assert ctx.perfil_do_dono() is None
    assert ctx.perfil_do_dono() is None  # sem dono no contexto


# --- Parte 4 ---------------------------------------------------------------

@pytest.mark.asyncio
async def test_dump_escopo_pagina_e_nao_traz_embeddings(monkeypatch):
    _ligar_multiusuario(monkeypatch, False)
    vs = _vs_com([(f"doc{i}", {"origin": "Local"}) for i in range(5)])
    dump = await vs.dump_escopo(lote=2)
    assert dump["documents"] == [f"doc{i}" for i in range(5)]
    assert len(dump["metadatas"]) == 5
    assert "embeddings" not in dump


@pytest.mark.asyncio
async def test_dump_escopo_por_chave(monkeypatch):
    _ligar_multiusuario(monkeypatch, True)
    vs = _vs_com([("acervo", {"origin": "Local"})],
                 {"ana": [("pessoal-ana", {"origin": "Conversa"})]})
    assert (await vs.dump_escopo(chave=""))["documents"] == ["acervo"]
    assert (await vs.dump_escopo(chave="ana"))["documents"] == ["pessoal-ana"]
    assert await vs.dump_escopo(chave="ninguem") == {}


@pytest.mark.asyncio
async def test_dump_escopo_vazio_e_sem_store(monkeypatch):
    _ligar_multiusuario(monkeypatch, False)
    vs = _vs_com([])
    assert await vs.dump_escopo() == {}
    vs._store = None
    assert await vs.dump_escopo() == {}


@pytest.mark.asyncio
async def test_dump_escopo_escopo_do_dono_atual(monkeypatch):
    _ligar_multiusuario(monkeypatch, True)
    vs = _vs_com([("acervo", {})], {"ana": [("pessoal-ana", {})]})
    with identidade.usar_dono("ana"):
        assert sorted((await vs.dump_escopo())["documents"]) == ["acervo", "pessoal-ana"]
    # Sem dono: sÃ³ o acervo.
    assert (await vs.dump_escopo())["documents"] == ["acervo"]
