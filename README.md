# CodingAgent

Agent de programare care primește cerințe în limbaj natural din terminal și lucrează într-un director ales la pornire. Modelul poate rula local (Ollama, LM Studio, llama.cpp) sau prin API (orice endpoint compatibil OpenAI).

## Ce trebuie să facă (din enunț)

- [ ] Păstrează conversația între cereri; utilizatorul poate întrerupe o cerere (Ctrl+C) și continuă în aceeași sesiune.
- [ ] Unelte pentru model: listare fișiere, citire fișiere, aplicare patch, rulare comenzi.
- [ ] Validează apelurile structurate, le afișează în terminal și trimite modelului rezultatele, inclusiv erorile și refuzurile. Pentru comenzi: stdout, stderr și codul de ieșire.
- [ ] Listarea, citirea și editarea rămân în directorul proiectului, inclusiv când o cale conține un symlink.
- [ ] Înainte de o editare sau o comandă, afișează diff-ul sau comanda exactă și cere acordul. Comenzile aprobate rulează din directorul proiectului, cu limită de timp.
- [ ] Limitează numărul de apeluri pe cerere și afișează la final modificările aplicate și rezultatul comenzilor.

## Echipa și zonele de responsabilitate

| Rol | Cine | Fișiere |
|---|---|---|
| **A – Sesiune & REPL** | @TODO | `cli.py`, `repl.py`, `conversation.py`, `__main__.py` |
| **B – Model & agent** | @TODO | `llm/`, `agent.py` |
| **C – Fișiere & sandbox** | @TODO | `sandbox.py`, `tools/registry.py`, `tools/fs.py`, `tools/patch.py` |
| **D – Execuție, aprobare, CI** | @TODO | `tools/shell.py`, `approval.py`, `ui.py`, `summary.py`, `.github/` |

`types.py` (contractele comune) și `pyproject.toml` se modifică doar printr-un PR anunțat tuturor.

## Structura proiectului

```
codingagent/
  __main__.py  cli.py  repl.py  conversation.py
  types.py               # ToolCall, ToolResult, ModelClient, Approver, Tool
  agent.py               # bucla model <-> unelte, limita de apeluri
  llm/      base.py  openai_compat.py  fake.py
  tools/    registry.py  fs.py  patch.py  shell.py
  sandbox.py  approval.py  ui.py  summary.py
tests/      test_<modul>.py
```

## Instalare și rulare

```bash
git clone https://github.com/th3mujd11/ucenicu-studentiolor.git
cd ucenicu-studentiolor
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env    # completează cheia API sau URL-ul modelului local

python -m codingagent /cale/catre/proiect
```

Model local cu Ollama: `ollama serve`, apoi în `.env` pune `OPENAI_BASE_URL=http://localhost:11434/v1` și `MODEL=qwen2.5-coder`.

**Nu comiteți niciodată `.env` sau chei API.**

## Cum lucrăm pe GitHub

### Reguli
- Pe `main` nu se face push direct. Totul intră prin **Pull Request** cu **1 aprobare** și CI verde.
- Un issue = un branch = un PR. PR-urile se îmbină cu **Squash and merge**.
- Lucrezi doar pe issues care îți sunt **asignate** ție.

### Pașii pentru fiecare task

```bash
git switch main && git pull                 # pornești mereu de la main actualizat
git switch -c feat/12-sandbox-symlinks      # <tip>/<nr-issue>-<descriere-scurta>

# lucrezi, faci commit-uri mici
git add -A && git commit -m "feat(sandbox): reject symlinks outside root"

ruff check . && ruff format . && pytest     # verifici local înainte de push
git push -u origin feat/12-sandbox-symlinks
```

Apoi pe GitHub: **Compare & pull request** → completezi șablonul → scrii `Closes #12` → ceri review.

Dacă `main` a avansat între timp:

```bash
git fetch origin && git rebase origin/main
git push --force-with-lease
```

### Denumiri
- Branch: `feat/`, `fix/`, `test/`, `docs/`, `chore/` + numărul issue-ului.
- Commit: `tip(zona): ce face`, la imperativ. Ex.: `fix(shell): report timeout as error`.

### Review
- Rotație: A face review la B, B la C, C la D, D la A.
- Răspundeți la review în maxim 24h.
- Verificați: face ce cere issue-ul, are teste, nu iese din directorul proiectului, nu aruncă excepții necontrolate.

### Board
Folosim tab-ul **Projects** (Todo → In progress → In review → Done). Când începi un issue, îl muți în *In progress*.

## Convenții de cod
- Python 3.11+, type hints, `ruff` pentru lint și formatare.
- Uneltele nu aruncă excepții spre agent: întorc `ToolResult(ok=False, error=...)`.
- Orice cale trece prin `sandbox.resolve()` înainte de orice operație pe disc.
- Orice editare sau comandă trece prin `Approver` înainte să ruleze.
- Testele folosesc `FakeModelClient` și `tmp_path`, fără rețea și fără chei API.
