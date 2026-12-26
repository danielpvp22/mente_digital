# HANDOFF — 2026-12-26 · perfil por dono (Partes 3-5) e a noite da faxina

> Documento autônomo: quem ler isto não participou da sessão.
> Repo: `danielpvp22/mente_digital`. Último commit de código no `master`: **`64f55cc8`**
> (pushed); o HEAD é o commit docs deste handoff. Suíte: **2393 passed, 1 skipped**
> (~82 s). `ruff check .` limpo. CI: o run de `64f55cc8` estava em andamento ao
> escrever; o vermelho anterior (`53db40b9`) era DERIVA do banco de advisories, não
> código — a correção e a prova estão em §3.6.
> Complementa o `HANDOFF_2026-08-13_vigia_convite_e_estado.md`: os itens §3.2-3.4
> daquele foram resolvidos nesta noite; credenciais/cert foram RE-MEDIDOS em §3.7.

---

## 1. ONDE ESTAMOS (conferido em 2026-12-26, não lembrado)

| item | estado |
|---|---|
| `master` | `64f55cc8` pushed; origin em dia; árvore só com o kit Docker (§3.1) |
| suíte Python | 2393 passed, 1 skipped (~82 s); `ruff check .` limpo |
| CI GitHub | vermelho em `53db40b9` foi drift do pip-audit (§3.6); corrigido em `64f55cc8` |
| `.env` de produção | `MULTIUSUARIO=true`, `APARELHOS=true`, **`TOKEN_LEGADO` segue default `true`** (§3.7) |
| credenciais de aparelho | as 3 ativas venceram 02/11/2026; **`expira_em=NULL` aplicado à noite** (§3.7) |
| cert Tailscale | válido por mais 67 dias (~mar/2027); rotação de 90 dias funcionando |
| runtime | `app.py --vigia`, `registrar_consumo --plantao`, `ajudante_watts` de plantão; driver **PawnIO não subiu** (watt de CPU fica `None`) |
| Basalt v0.11.0 | de pé na 8090 (Qwen4-35B-A3B, Muse-Glimmer-1.5-Coder393, Inkling-2-Mini) |

## 2. O QUE ENTROU (duas sessões; commits em ordem)

**Sessão "glimmer coder"** (26/12, 00:26-01:00 — Muse-Glimmer-1.5-Coder393 via Basalt;
76 requisições medidas no `config_muse_glimmer.totals.json`) fechou os DOIS TODOs que
o multiusuário deixou plantados em `etl.py`:

- `c2c5d3e6` — **Parte 3**: `ctx.perfil_conversa` por-dono (`perfis_por_dono` +
  `perfil_do_dono()` no hot-path: sem IO, fail-closed — sem dono, `None`, nunca o
  perfil de outro).
- `5dc97655` — **Parte 4**: `VectorStore.dump_escopo` público (paginado, SEM
  embeddings; `chave=None`/`""`/`<dono>`); o snapshot diário conta os chunks pessoais
  por dono **só no log** (a tabela `base_snapshot` é da máquina, não do dono).

**Sessão de revisão/continuação** (26/12):

- `a0546bf4` — **fix(ocr)**: `CREATE_NO_WINDOW` no `Popen` do llama-server (janela
  preta sob `pythonw.exe`). A glimmer escreveu e deixou sem commitar E sem rodar;
  aqui foi validado (20/20 com R: montado — sem o ramdisk, 8 dos 20 falham por
  `FileNotFoundError 'R:\\'`, é ambiental) e commitado.
- `e3923bb8` — **feat(perfil) Parte 5**: `aquecer_perfis_por_dono()` (etl.py) ligada
  no lifespan do `main.py` quando `multiusuario_habilitado` + 2 testes. Fecha o gap:
  com multiusuário ligado, o diapasão ficava MUDO entre o boot e o primeiro idle de
  cada dono, embora o perfil já existisse no banco de dias.
- `53db40b9` — docs: primeira versão deste handoff.
- `79735d5a` — **fix(scripts)**: `CREATE_NO_WINDOW` nos filhos da renovação do cert
  (netstat/taskkill/configurar_tailscale→tailscale.exe) — backlog antigo auditado e
  commitado; mesma família do incidente de 13/08 e do fix(ocr).
- `64f55cc8` — **fix(ci)**: o audit de deps leva o teto py3.10 documentado
  (`scripts/ci_audit.py` + 6 testes + workflow). Ver §3.6.
- (este commit docs) — handoff atualizado com o estado medido da noite.

**Cadeia multiusuário verificada ponta a ponta**: `summarize_dump` → `_por_dono` →
`usar_dono` → `_atualizar_perfil` → `db.ler/salvar_perfil` (filtram por ContextVar,
`exigir_dono` com o multiusuário ligado) → `perfis_por_dono` → `perfil_do_dono()` no
hot-path. O boot do `main.py` continua carregando o `DONO_PADRAO` no valor único — o
comportamento de quando o multiusuário está desligado.

⚠ Os commits da glimmer têm mensagem **só com subject** — fogem do DNA do projeto
(corpo com causa-raiz e medição). O corpo que faltou está aqui.

## 3. O QUE FALTA — em ordem de quem destrava o quê

### 3.1 Kit Docker — GUARDADO por decisão do dono (26/12)

Não commitado desde 13/09: `Dockerfile` (archs `86;89`, `chmod +x` do entrypoint),
`docker/entrypoint.sh` (recusa GPU/modelo ausente antes do uvicorn), `docs/DOCKER.md`
(runbook do PC destino), `tests/test_docker_kit.py` (o contrato textual JÁ está na
suíte), `.gitattributes`, e updates de `ARQUITETURA.md`/`README.md`/`docker-compose.yml`
(caminhos `/app/dados` forçados, `MENTE_WHISPER_DEVICE=cpu`, `start_period: 900s`,
`restart: unless-stopped`). O que falta é o **`docker build` com GPU de ponta a
ponta** num host Linux com NVIDIA Container Toolkit.

### 3.2 Scripts tailscale/cert — ✅ RESOLVIDO (26/12, `79735d5a`)

Auditados e commitados: eram a mesma família `CREATE_NO_WINDOW` (a renovação roda sob
`pythonw.exe` da Tarefa Agendada e piscava janela preta de madrugada). 19/19 testes,
ruff limpo. O aviso de NÃO por a flag no `Popen` do `_subir_vigia` (lá vai
`DETACHED_PROCESS`, e o Windows ignora `CREATE_NO_WINDOW` junto) está no código.

### 3.3 `stash@{0}` (05/08) — ✅ DESCARTADO (26/12)

Auditoria: **superado** pelo `cdcf0fed` (08/08, PR #112), que trouxe as alças de
redimensionar em forma mais completa (módulo `redimensionar`, 35 testes, a nuance de
DPI — "a faixa volta no `resized`" — e a ordem indivisível `reservar_borda`→`instalar`
dentro de `ativar`). O único resíduo do stash é a ordem relativa
`arredondar`↔`ativar` nos eventos: claim cosmética de 05/08, 4,5 meses sem medição,
e no master os dois handlers rodam em todo `resized` e convergem para o mesmo estado
final. O patch segue recuperável em **`7303d9fc`** até o git gc. Se um dia aparecer
artefato de canto de 1 quadro: inverter a ordem dos registros em `app.py`.

### 3.4 Push — ✅ FEITO (26/12)

Direto no master: o workflow dispara em `push: branches: [master]`, ou seja, a
validação de CI é a MESMA de um PR (pytest + ruff + cobertura + bandit + pip-audit).
`origin/master` em dia.

### 3.5 Arestas conhecidas e NÃO consertadas

- **Conversa de small talk não refina o perfil**: o `if not atomos: return` do
  `summarize_dump` (etl.py) pula `_atualizar_perfil`. Pré-existente. Se for mudar,
  medir o custo antes (uma chamada de LLM a mais por conversa no idle).
- **Testes de OCR dependem do R:** — sem o ramdisk (`MENTE_OCR_TMP_DIR=R:\ocr`),
  8 de 20 falham com `FileNotFoundError 'R:\\'`. É AMBIENTAL. E o `lastfailed` do
  pytest PRESERVA entradas entre corridas de subconjunto: remontar e re-rodar antes
  de concluir que algo quebrou.
- **Armadilha velha continua valendo**: `MENTE_PESQUISA_AGENDADA_INTERVALO_SECONDS`
  (vs `..._SECONDS`) é engolida calada pelo pydantic — documentada em ARQUITETURA.md.

### 3.6 O CI vermelho de 26/12 foi DERIVA — e a frente de verdade é o py3.10 EOL

Verde em 14/08, vermelho em 26/12 com os **mesmes pins**: o que mudou foi o banco de
advisories. 98 vulnerabilidades em 4 deps, e em py3.10 **nenhuma tem correção
aplicável**: `filelock 4.1.0` (toda linha ≥4.1.1 exige py≥3.11; 44 CVEs), `pillow
12.3.0` (13.0.0 exige py≥3.11; 43 CVEs), `soupsieve 2.10` (3.0.2+ exige py≥3.11.5;
3 CVEs), `orjson 3.13.0` (é a ÚLTIMA do mundo e o advisory diz "security" — não há
release corrigida em lugar nenhum; 4 PYSECs; mãe: `langsmith 0.14.17` puxado pelo
`langchain-core 1.7.7`; langsmith mais novo migra para `meteorjson` — reavaliar a
cadeia quando ela permitir).

Correção de hoje (`64f55cc8`): `scripts/ci_audit.py` roda o mesmo
`pip-audit --skip-editable --format json` e só ignora vulnerabilidade cuja dep está
**exatamente** no teto `TECHOS_PY310`; qualquer outra reprova. O portão se REARMA
sozinho quando a base migrar (versão resolvida fora do teto → gate cobra de novo).
Validado em venv py3.10 limpa reproduzindo o job do CI. 6 testes puros do separador.

**A frente de verdade**: a produção é 3.10 (conda `llama-omni` 3.10.20; Docker
python3.10) e **3.10 está EOL desde out/2026** — é por isso que o ecossistema está
abandonando a linha. Migrar para 3.11/3.12: rebuild do conda, base do Docker, e
revalidar o stack GPU (llama-cpp-python, torch, faster-whisper, chromadb) no novo
Python. Com a migração, os tetos somem sozinhos (resolver pega filelock 4.3+,
pillow 13, soupsieve 4) — e o `orjson`/langsmith→meteorjson deve ser re-auditado.

### 3.7 Credenciais e o legado — a previsão de 13/08 se cumpriu; RESOLVIDA à noite

A manhã de 26/12 o dono abriu o aplicativo e recebeu "acesso bloqueado, muitas
tentativas". Diagnóstico completo (trilha `auditoria` + `mente.log` + tailnet):

1. As 3 credenciais ativas ("janela do PC", "celular do dono", "navegador
   duckduckgo") venceram `expira_em = 2026-11-02` — 90 dias do pareamento de
   04/08 (`config.py: aparelhos_expira_dias = 90`). O gate EXECUTA a expiração
   ANTES do segredo (`aparelhos.py: _expirado`) → toda autenticação cai em
   `motivo=expirado`.
2. O app retrya sozinho; o castigo progressivo por IP (2 falhas livres, dobra
   até o teto de 900 s) sobe ao teto e cada retry o REARMA — a janela de 900 s
   nunca vence enquanto o cliente insistir. Daí o "bloqueado por tentativas".
3. O IP martelando era o próprio PC: `100.84.109.14` = Self do tailnet
   (`sechex-blrzc2v`), pela credencial da JANELA DO PC (`62aa5b89`, a mesma do
   `MENTE_JANELA_CREDENCIAL` do `.env`). Quem abriu o app foi a janela; o celular
   (`100.67.212.122`, Redmi) nem chegou na tentativa — último uso dele: 19/08.

**Fix aplicado (26/12)**: `UPDATE aparelhos SET expira_em = NULL` nas 3 ativas
expiradas. `NULL` = "sem data = não expira" (`_expirado` devolve False; é o
estado que o próprio `parear` cria com `expira_dias <= 0`). Validado no gate PURO
(`aparelhos.avaliar`) com a credencial real da janela: antes → `expirado`; depois
→ `ok, usuario=daniel`. Controles: castigo ativo e segredo errado continuam
recusando. O castigo vivia em RAM e o app estava derrubado — morreu com o
processo. **Abrir o aplicativo de novo resolve; o celular também volta a entrar**
(a credencial que ele já guarda voltou a valer, sem re-pareamento).

- O flip do legado (§3.3 do handoff de 13/08) continua pendente por decisão do
  dono, mas deixou de ter urgência de expiração. Falta a dúvida do Passo 2
  (handoff de 05/08): a "janela do PC" tem `ultimo_uso = 2026-10-09` por via não
  provada — investigar antes de tratá-la como autenticada pela credencial própria.
- ⚠ Pareamentos NOVOS ainda saem com 90 dias (`MENTE_APARELHOS_EXPIRA_DIAS`,
  default 90). Se o dono não quiser o relógio de novo: `=0` no `.env` (o
  pareamento já nasce sem prazo) — ou voltar a renovar.
- A metade TLS da previsão está resolvida: cert válido por mais 67 dias
  (~mar/2027); `79735d5a` matou a janela preta da madrugada da renovação.

## 4. ⚑ ARMADILHAS QUE ESTA SESSÃO PAGOU

- **CI vermelho ≠ código de hoje**: comparar com a data do último run verde antes de
  culpar o commit (aqui: verde em 14/08 com os MESMES pins → drift do advisory DB).
- **PowerShell grava redirect em UTF-16**: `gh run view --log-failed > arquivo` chega
  embaralhado para o Python; usar `cmd /c "... > arquivo"` ou ler o stream.
- **"security" como Fix Version no pip-audit** = não existe release com a correção —
  não procure pin inexistente; meça o `requires_python` da linha corrigida (aqui:
  todas ≥3.11, e a produção é 3.10).
- **UTF-8 duplamente codificado** em `tests/test_perfil_por_dono_e_dump_escopo.py`
  ("sÃ³"/"nÃ£o" em duas linhas): ferramenta de edição falha em `oldString` com
  acento. Âncora em linhas sem acento, ou anexe via Python com CRLF/UTF-8 explícito.
- **Dois Pythons na mesma noite**: `uv` py3.14/pytest 9.2.0 e conda `llama-omni`
  py3.10/pytest 9.1.1. O canônico é o **conda** (CLAUDE.md).
- **Sessão de IA deixa trabalho validado sem commitar**: abrir sempre com
  `git status` + `git log origin/master..HEAD` + `.pytest_cache/v/cache/lastfailed`.
- **`.totals.json` do Basalt** (`config_<modelo>.totals.json`) é prova de quando o
  modelo foi de fato usado (`since` é epoch) — útil para auditar sessões futuras.

## 5. PRÓXIMOS PASSOS SUGERIDOS (em ordem)

1. **Decidir o flip do legado** (§3.7) — a expiração já foi resolvida à noite
   (`expira_em=NULL` nas 3 ativas); falta investigar a via do `ultimo_uso` de
   09/10 da "janela do PC" e então `MENTE_APARELHOS_TOKEN_LEGADO=false`.
2. **Migração py3.10 → 3.11/3.12** (§3.6) — EOL desde out/2026; ao migrar, os tetos
   do `ci_audit.py` saem sozinhos e o stack GPU precisa de revalidação.
3. **Kit Docker e2e** (§3.1) — quando houver host Linux com GPU; o contrato textual
   já está na suíte.
4. **Small talk refinar perfil** (§3.5) — medir antes (uma chamada de LLM a mais por
   conversa no idle).
