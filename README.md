# Ucenicu Studentilor

Proiectul nostru pentru materie: un agent de programare care ruleaza in terminal. Ii scrii ce vrei sa faca (in limbaj natural), el se uita prin fisierele din folderul pe care i l-ai dat la pornire, propune modificari, ruleaza comenzi si iti arata ce a facut.

In spate e un model de limbaj. Il putem rula local cu Ollama sau putem folosi un API (OpenAI, Groq, etc). Codul e scris in Python.

## Ce trebuie sa stie sa faca

- tine minte conversatia intre cereri, si poti sa opresti o cerere cu Ctrl+C fara sa pierzi tot
- modelul are unelte: listeaza fisiere, citeste fisiere, aplica patch-uri, ruleaza comenzi
- verificam ce cere modelul inainte sa executam, afisam in terminal si ii trimitem inapoi rezultatul (si erorile, si cand userul zice nu). La comenzi trimitem stdout, stderr si exit code
- nu iese din folderul proiectului, nici prin symlink-uri
- inainte de orice editare sau comanda arata diff-ul / comanda si intreaba userul. Comenzile au timeout
- are o limita de apeluri pe cerere si la final zice ce a modificat si ce comenzi a rulat

## Cine ce face

- **A (@anisuka0909)** – partea de terminal: pornirea, conversatia, Ctrl+C
- **B (@th3mujd11)** – legatura cu modelul (Ollama / API) si bucla principala a agentului
- **C (@alersi07)** – citit/listat/editat fisiere + sa nu iasa din folder
- **D (@Ileana)** – rularea comenzilor, confirmarile, afisarea, testele pe GitHub

Fiecare are fisierele lui, ca sa nu ne calcam pe picioare. Daca ai nevoie sa schimbi ceva la altcineva, ii zici inainte.

## Structura codului

Doar numele, fara cod. Litera din paranteza e cine se ocupa de fisier.

```
codingagent/
├── __init__.py
├── __main__.py              (A)  intrarea pentru `python -m codingagent <folder>`
│     main()
│
├── config.py                (B)  citeste .env si setarile
│     class Config
│       from_env()
│
├── repl.py                  (A)  terminalul: citeste cererile, tine conversatia, Ctrl+C
│     class Repl
│       run()
│       read_input()
│       handle_interrupt()
│       print_welcome()
│
├── session.py               (A)  istoricul conversatiei intre cereri
│     class Session
│       add_user_message()
│       add_assistant_message()
│       add_tool_result()
│       get_messages()
│       rollback_last_turn()      # cand cererea e oprita cu Ctrl+C
│       clear()
│
├── llm.py                   (B)  legatura cu modelul (Ollama / API, compatibil OpenAI)
│     class LLMClient
│       chat()
│       _build_request()
│       _parse_response()
│     class FakeLLMClient          # pentru teste, raspunsuri fixe
│       chat()
│
├── agent.py                 (B)  bucla principala: model -> unelte -> model
│     class Agent
│       handle_request()
│       _step()
│       _dispatch_tool_call()
│       _check_call_limit()
│     class CallLimitExceeded(Exception)
│
├── tools.py                 (B + C + D)  descrierile uneltelor trimise modelului
│     TOOL_SCHEMAS
│     class ToolRegistry
│       register()
│       get()
│       schemas()
│       execute()
│
├── sandbox.py               (C)  sa nu iesim din folderul proiectului (nici prin symlink)
│     class Sandbox
│       resolve()
│       is_inside()
│       ensure_inside()
│     class SandboxError(Exception)
│
├── files.py                 (C)  unelte pe fisiere
│     class FileTools
│       list_files()
│       read_file()
│       apply_patch()
│       _make_diff()
│     class PatchError(Exception)
│
├── commands.py              (D)  rularea comenzilor cu timeout
│     class CommandRunner
│       run()
│     class CommandResult           # stdout, stderr, exit_code, timed_out
│
├── approval.py              (D)  intreaba userul inainte de editari / comenzi
│     class Approver
│       confirm_patch()
│       confirm_command()
│       _ask_yes_no()
│     class AutoApprover            # pentru teste
│
├── display.py               (D)  afisarea in terminal
│     class Display
│       show_assistant()
│       show_tool_call()
│       show_tool_result()
│       show_diff()
│       show_command()
│       show_error()
│       show_summary()
│
└── summary.py               (D)  rezumatul de la final: ce s-a modificat, ce comenzi au rulat
      class RunSummary
        record_edit()
        record_command()
        render()

tests/
├── conftest.py                    # fixture-uri comune (folder temporar, FakeLLMClient)
├── test_session.py          (A)
├── test_repl.py             (A)
├── test_llm.py              (B)
├── test_agent.py            (B)
├── test_sandbox.py          (C)
├── test_files.py            (C)
├── test_commands.py         (D)
├── test_approval.py         (D)
└── test_summary.py          (D)

.github/workflows/ci.yml     (D)  ruleaza ruff + pytest la fiecare PR
pyproject.toml                    dependinte, `pip install -e ".[dev]"`
.env.example                      exemplu de configurare
```

## Cum ne organizam

Toate taskurile sunt issues pe GitHub, facute cu template-ul de Task. Fiecare issue are un singur om pe el (Assignees) si un milestone:

- M0 – setup (structura, reguli, CI)
- M1 – prima versiune care merge cap-coada
- M2 – partea de siguranta: confirmari, folder, timeout, limite
- M3 – teste, rezumatul final, readme, prezentare

Deadline-urile le stabilim impreuna. Avem si board in tab-ul Projects: cand te apuci de ceva il muti pe In progress, ca sa stie si ceilalti.

Lucrezi doar pe ce e pus pe tine. Daca vrei sa iei altceva, intrebi pe grup.

## Cum lucram cu git

Pe `main` nu da nimeni push direct, e protejat. Pentru fiecare issue:

```bash
git switch main
git pull
git switch -c feat/12-ceva-scurt
# lucrezi, dai commit
git push -u origin feat/12-ceva-scurt
```

Dupa care faci Pull Request pe GitHub, scrii `Closes #12` in descriere si ceri review. Cand e aprobat si testele sunt verzi, dai **Squash and merge**.

Review-urile le facem pe rand: A se uita la PR-urile lui B, B la C, C la D, D la A. Incercam sa raspundem in aceeasi zi sau a doua zi. PR-uri mici, ca altfel nu le citeste nimeni.

## Comunicare

- ce tine de un task anume scriem pe issue sau pe PR, ca sa ramana acolo
- daca esti blocat de mai mult de o zi, zici pe grup si pui label-ul `blocked`

## Cum il pornesti

```bash
git clone https://github.com/th3mujd11/ucenicu-studentiolor.git
cd ucenicu-studentiolor
python -m venv .venv
source .venv/bin/activate      # pe Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

**Cu Ollama (local, gratis):**

```bash
ollama pull qwen2.5-coder
ollama serve
```

Copiezi `.env.example` in `.env` si alegi providerul cu `PROVIDER`.

In `.env` pui:

```
PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434/v1
OLLAMA_API_KEY=ollama
MODEL=qwen2.5-coder
```

**Cu Gemini (API):** iei o cheie din Google AI Studio si pui in `.env`:

```
PROVIDER=gemini
GEMINI_API_KEY=cheia_ta
GEMINI_MODEL=gemini-2.5-flash
```

`GEMINI_BASE_URL` are deja valoare implicita, nu trebuie pus. Daca o variabila lipseste se folosesc valorile implicite (Ollama local, `qwen2.5-coder`). Optional: `MAX_CALLS` (implicit 20) si `LLM_TIMEOUT` in secunde (implicit 120).

Apoi:

```bash
python -m codingagent /calea/catre/un/proiect
```

`.env` nu se pune pe git niciodata, e deja in `.gitignore`. Exemplu e in `.env.example`.

## Teste

```bash
pytest
ruff check .
```

Le ruleaza si GitHub automat la fiecare PR. Testele nu au nevoie de model sau de cheie, folosim un model fals care da raspunsuri fixe.
