# HANDOFF — 2026-12-26 · perfil por dono (Partes 3-5) e o OCR commitado

> Documento autônomo: quem ler isto não participou da sessão.
> Repo: `danielpvp22/mente_digital`. `master` = **`e3923bb8`** (local, **4 commits
> não empurrados**). Suíte: **2387 passed, 1 skipped** (~76 s). `ruff check .` limpo.

---

## 1. ONDE ESTAMOS (conferido em 2026-12-26, não lembrado)

| item | estado |
|---|---|
| `master` | `e3923bb8` — 4 commits locais à frente de `origin/master` (§3.4) |
| suíte Python | 2387 passed, 1 skipped (~76 s); `ruff check .` limpo |
| árvore de trabalho | kit Docker (13/09) + scripts tailscale/cert **não commitados** (§3.1-3.2) |
| `stash@{0}` | "resize-que-trava-a-janela" no `app.py` (05/08) — intocado (§3.3) |
| testes de OCR | 20/20 — **exigem R: montado** (`MENTE_OCR_TMP_DIR=R:\ocr`) |
| runtime | `app.py --vigia`, `registrar_consumo --plantao`, `ajudante_watts` de plantão; driver **PawnIO não subiu** (watt de CPU fica `None`) |
| Basalt v0.11.0 | de pé na 8090 (Qwen4-35B-A3B, Muse-Glimmer-1.5-Coder393, Inkling-2-Mini) |

## 2. O QUE ENTROU (duas sessões, quatro commits)

**Sessão "glimmer coder"** (26/12, 00:26-01:00 — Muse-Glimmer-1.5-Coder393 via Basalt;
76 requisições medidas no `config_muse_glimmer.totals.json` do Basalt) fechou os DOIS
TODOs que o multiusuário deixou plantados em `etl.py`:

- `c2c5d3e6` — **Parte 3**: `ctx.perfil_conversa` virou por-dono (`perfis_por_dono`
  + `perfil_do_dono()` no hot-path: sem IO, fail-closed — sem dono, `None`, nunca o
  perfil de outro).
- `5dc97655` — **Parte 4**: `VectorStore.dump_escopo` público (paginado, SEM
  embeddings; `chave=None`/`""`/`<dono>`); o snapshot diário passa a contar os chunks
  pessoais por dono **só no log** (a tabela `base_snapshot` é da máquina, não do dono).

⚠ Os dois commits têm mensagem **só com subject** — fogem do DNA do projeto (corpo
com causa-raiz e medição). O corpo que faltou está aqui.

**Sessão de revisão/continuação** (26/12):

- `a0546bf4` — **fix(ocr)**: `CREATE_NO_WINDOW` no `Popen` do llama-server (janela
  preta sob `pythonw.exe` — sintoma de LOLBin que já custou uma caça inteira em
  13/08). Escrito pela sessão glimmer, deixou sem commitar E sem rodar; aqui foi
  validado (20/20 com R: montado) e commitado.
- `e3923bb8` — **feat(perfil) Parte 5**: `aquecer_perfis_por_dono()` (etl.py) ligada
  no lifespan do `main.py` quando `multiusuario_habilitado` + 2 testes. Fecha o gap:
  com multiusuário ligado, o diapasão ficava MUDO entre o boot e o primeiro idle de
  cada dono, embora o perfil já existisse no banco de dias.

**Cadeia verificada ponta a ponta**: `summarize_dump` → `_por_dono` → `usar_dono`
→ `_atualizar_perfil` → `db.ler/salvar_perfil` (filtram por ContextVar, `exigir_dono`
com o multiusuário ligado) → `perfis_por_dono` → `perfil_do_dono()` no hot-path. O
boot do `main.py` continua carregando o `DONO_PADRAO` no valor único — o
comportamento de quando o multiusuário está desligado.

## 3. O QUE FALTA — em ordem de quem destrava o quê

### 3.1 Kit Docker — GUARDADO por decisão do dono (26/12)

Não commitado desde 13/09: `Dockerfile` (archs `86;89`, `chmod +x` do entrypoint),
`docker/entrypoint.sh` (recusa GPU/modelo ausente antes do uvicorn), `docs/DOCKER.md`
(runbook do PC destino), `tests/test_docker_kit.py` (o contrato textual JÁ está na
suíte), `.gitattributes`, e updates de `ARQUITETURA.md`/`README.md`/`docker-compose.yml`
(caminhos `/app/dados` forçados, `MENTE_WHISPER_DEVICE=cpu`, `start_period: 900s`,
`restart: unless-stopped`). O que falta é o **`docker build` com GPU de ponta a
ponta** num host Linux com NVIDIA Container Toolkit.

### 3.2 Scripts tailscale/cert

`scripts/configurar_tailscale.py` + `scripts/renovar_cert.py` + testes — mudanças
não commitadas, mais velhas que hoje. Auditar antes de commitar.

### 3.3 `stash@{0}` (05/08)

"resize-que-trava-a-janela" no `app.py` (17+/2-). Quatro meses parado: auditar se
ainda vale ou descartar.

### 3.4 Push dos 4 commits

Decisão do dono: empurrar direto (a sessão glimmer já foi direto no master) ou
converter em PRs (convenção do projeto com `closes #NN`).

### 3.5 Arestas conhecidas e NÃO consertadas

- **Conversa de small talk não refina o perfil**: o `if not atomos: return` do
  `summarize_dump` (etl.py) pula `_atualizar_perfil`. Pré-existente (o call-site não
  mudou nos commits de hoje).
- **Testes de OCR dependem do R:** — sem o ramdisk, 8 de 20 falham com
  `FileNotFoundError 'R:\\'`. É AMBIENTAL, não código. O `lastfailed` do pytest
  PRESERVA entradas entre corridas de subconjunto: remontar e re-rodar antes de
  concluir que algo quebrou.
- **Armadilha velha continua valendo**: `MENTE_PESQUISA_AGENDADA_INTERVALO_SECONDS`
  (vs `..._SECONDS`) é engolida calada pelo pydantic — documentada em ARQUITETURA.md.

## 4. ⚑ ARMADILHAS QUE ESTA SESSÃO PAGOU

- **UTF-8 duplamente codificado** em `tests/test_perfil_por_dono_e_dump_escopo.py`
  ("sÃ³"/"nÃ£o" em duas linhas): ferramenta de edição falha em `oldString` com
  acento. Âncora em linhas sem acento, ou anexe via Python com CRLF/UTF-8 explícito.
- **Dois Pythons na mesma noite**: `uv` py3.14/pytest 9.2.0 e conda `llama-omni`
  py3.10/pytest 9.1.1. O canônico é o **conda** (CLAUDE.md); os pyc 3.14 das 00:36
  foram corrida paralela, não a que vale.
- **Sessão de IA deixa trabalho validado sem commitar**: abrir sempre com
  `git status` + `git log origin/master..HEAD` + `.pytest_cache/v/cache/lastfailed`.
- **`.totals.json` do Basalt** (`config_<modelo>.totals.json`) é prova de quando o
  modelo foi de fato usado (`since` é epoch) — útil para auditar sessões futuras.

## 5. PRÓXIMOS PASSOS SUGERIDOS

1. Decidir §3.4 (push) — os quatro commits estão prontos e verdes.
2. Auditar §3.2 (diffs pequenos).
3. Quando houver host Linux com GPU: §3.1 (build de ponta a ponta).
4. Se small talk deve refinar perfil: mover `_atualizar_perfil` para antes do
   `return` do `if not atomos` — medir o custo (uma chamada de LLM a mais por
   conversa no idle) antes.
