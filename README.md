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

- **A (@TODO)** – partea de terminal: pornirea, conversatia, Ctrl+C
- **B (@TODO)** – legatura cu modelul (Ollama / API) si bucla principala a agentului
- **C (@TODO)** – citit/listat/editat fisiere + sa nu iasa din folder
- **D (@TODO)** – rularea comenzilor, confirmarile, afisarea, testele pe GitHub

Fiecare are fisierele lui, ca sa nu ne calcam pe picioare. Daca ai nevoie sa schimbi ceva la altcineva, ii zici inainte.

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

- intrebari rapide pe grup
- ce tine de un task anume scriem pe issue sau pe PR, ca sa ramana acolo
- o data pe saptamana ne vedem 15 min: ce am facut, ce urmeaza, unde ne-am blocat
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

In `.env` pui:

```
OPENAI_BASE_URL=http://localhost:11434/v1
OPENAI_API_KEY=ollama
MODEL=qwen2.5-coder
```

**Cu API:** pui in `.env` cheia ta si modelul, fara `OPENAI_BASE_URL`.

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
