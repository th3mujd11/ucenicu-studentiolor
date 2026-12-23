"""(B) Bucla principala: model -> unelte -> model."""

<<<<<<< Updated upstream
=======
import json

SYSTEM_PROMPT = (
    "Esti un agent de programare care lucreaza intr-un singur folder. "
    "Foloseste uneltele list_files, read_file, apply_patch, run_command. "
    "Citeste fisierele inainte sa le modifici. Nu iesi din folder. "
    "Raspunde scurt si spune ce ai modificat."
)

>>>>>>> Stashed changes

class CallLimitExceeded(Exception):
    """Prea multe apeluri intr-o singura cerere."""


class Agent:
<<<<<<< Updated upstream
=======

>>>>>>> Stashed changes
    def __init__(self, llm, tools, session, display, summary, max_calls=20):
        ...

<<<<<<< Updated upstream
    def handle_request(self, user_input):
        ...

    def _step(self):
        ...
=======
    # ---------------------------------------------------------------- public

    def handle_request(self, user_input):
        """
        1. reset: call_count = 0, summary.reset()
        2. session.add_user_message(user_input)
        3. bucla:
             assistant = self._step()
             fara tool_calls -> return content (sau "" daca e None)
             altfel, pentru fiecare tool_call:
                 verifica limita; daca e depasita -> _skip_tool_calls(restul), raise
                 _dispatch_tool_call(tool_call); call_count += 1
        4. except CallLimitExceeded / RuntimeError -> display.show_error, return None
           KeyboardInterrupt NU se prinde (Repl face rollback).
        5. finally: display.show_summary(summary.render())
        """
        self.call_count = 0
        self.summary.reset()
        self.session.add_user_message(user_input)
        try:
            while True:
                assistant = self._step()
                tool_calls = assistant["tool_calls"]
                if not tool_calls:
                    return assistant["content"] or ""
                # enumerate da indexul corect chiar daca doua apeluri sunt identice
                # (tool_calls.index() ar gasi mereu primul element egal)
                for i, tool_call in enumerate(tool_calls):
                    try:
                        self._check_call_limit()
                    except CallLimitExceeded:
                        # apelurile ramase primesc un rezultat "nu s-a rulat",
                        # altfel API-ul refuza urmatoarea cerere (400)
                        self._skip_tool_calls(tool_calls[i:])
                        raise  # prinsa mai jos -> show_error
                    self._dispatch_tool_call(tool_call)
                    self.call_count += 1
        except (CallLimitExceeded, RuntimeError) as e:
            self.display.show_error(str(e))
            return None
        finally:
            self.display.show_summary(self.summary.render())

    # --------------------------------------------------------------- un pas

    def _step(self):
        """Un apel catre model.

        1. _check_call_limit()
        2. response = llm.chat(session.get_messages(), tools=tools.schemas())
        3. call_count += 1
        4. tool_calls = _normalize_tool_calls(response.get("tool_calls") or [])
        5. session.add_assistant_message(content, tool_calls)  # INAINTE de unelte
        6. daca exista content -> display.show_assistant(content)
        7. return {"content": content, "tool_calls": tool_calls}
        """
        self._check_call_limit()
        response = self.llm.chat(self.session.get_messages(), tools=self.tools.schemas())
        self.call_count += 1
        tool_calls = self._normalize_tool_calls(response.get("tool_calls") or [])
        content = response.get("content")
        self.session.add_assistant_message(content, tool_calls)
        if content:
            self.display.show_assistant(content)
        return {"content": content, "tool_calls": tool_calls}

    def _normalize_tool_calls(self, tool_calls):
        """Aduce fiecare tool_call la forma:
            {"id": ..., "type": "function",
             "function": {"name": ..., "arguments": ...}}

        """
        #Flat form: "function": tool_call copies the whole dict (including any id) into function, and ignores an id the model already sent. Build it explicitly:
        normalized = []
        for index, tool_call in enumerate(tool_calls):
            # copie: nu modificam dict-ul primit de la LLM
            tool_call = dict(tool_call)
            if "function" not in tool_call:
                # forma plata {"name", "arguments"} (unele modele locale)
                # -> construim explicit forma OpenAI, pastrand id-ul daca exista
                tool_call = {
                    "id": tool_call.get("id"),
                    "type": "function",
                    "function": {
                        "name": tool_call.get("name"),
                        "arguments": tool_call.get("arguments", {}),
                    },
                }
            tool_call.setdefault("type", "function")
            # prinde si id lipsa, None sau "" -> generam unul unic;
            # acelasi id ajunge in mesajul assistant si in rezultatul uneltei
            if not tool_call.get("id"):
                tool_call["id"] = f"call_{self.call_count}_{index}"
            normalized.append(tool_call)
        return normalized
>>>>>>> Stashed changes

    # -------------------------------------------------------------- unelte

    def _dispatch_tool_call(self, tool_call):
<<<<<<< Updated upstream
        ...

    def _check_call_limit(self):
        ...
=======
        """Ruleaza o unealta si trimite rezultatul in sesiune. Intoarce textul."""
        name = tool_call["function"]["name"]
        tool_call_id = tool_call["id"]

        # JSON invalid de la model -> trimitem eroarea inapoi ca rezultat,
        # ca modelul sa-si vada greseala si sa reincerce. Fara asta ValueError
        # ar opri cererea si apelul ar ramane fara rezultat (400 la urmatoarea).
        try:
            arguments = self._parse_arguments(tool_call["function"].get("arguments"))
        except ValueError as e:
            text = f"Argumente invalide pentru {name}: {e}"
            self._send_result(name, tool_call_id, text)
            return text

        self.display.show_tool_call(name, arguments)
        try:
            result = self.tools.execute(name, arguments)
        except Exception as e:  # orice eroare a uneltei ajunge la model, nu opreste agentul
            text = f"Eroare la rularea uneltei {name}: {e}"
        else:
            text = self._to_text(result)

        self._send_result(name, tool_call_id, text)
        return text

    @staticmethod
    def _parse_arguments(arguments):
        """str JSON -> dict; dict -> la fel; "" sau None -> {}.

        JSON invalid sau ceva ce nu e obiect -> ValueError cu mesaj clar.
        """
        # fara argumente -> unealta fara parametri
        if arguments is None:
            return {}
        # Ollama trimite uneori dict direct, OpenAI/Gemini trimit string JSON
        if isinstance(arguments, str):
            if not arguments.strip():
                return {}
            try:
                arguments = json.loads(arguments)
            except json.JSONDecodeError as e:
                # from None: ascunde traceback-ul intern, mesajul e suficient
                raise ValueError(f"JSON invalid: {e.msg}") from None
        # unealta primeste **arguments, deci trebuie obiect (nu lista / numar)
        if not isinstance(arguments, dict):
            raise ValueError(
                f"Argumentele trebuie sa fie un obiect JSON, nu {type(arguments).__name__}"
            )
        return arguments

    def _send_result(self, name, tool_call_id, text):
        """display.show_tool_result + session.add_tool_result."""
        self.display.show_tool_result(name, text)
        self.session.add_tool_result(tool_call_id, text)

    def _skip_tool_calls(self, tool_calls):
        """Pentru fiecare tool_call nerulat adauga un rezultat "Nu s-a rulat: ...".


        """
        for tool_call in tool_calls:
            name = tool_call["function"]["name"]
            tool_call_id = tool_call["id"]
            text = f"Nu s-a rulat: {name} (limita de apeluri depasita)"
            self._send_result(name, tool_call_id, text)

    # ------------------------------------------------------------- utilitare

    @staticmethod
    def _to_text(result):
        """API-ul accepta doar text: None -> "", str -> la fel,
        obiect (ex CommandResult) -> vars(), apoi json.dumps(ensure_ascii=False,
        default=str); daca tot nu merge -> str(result).
        """
        if result is None:
            return ""
        if isinstance(result, str):
            return result
        try:
            return json.dumps(vars(result), ensure_ascii=False, default=str)
        except Exception:
            try:
                return json.dumps(result, ensure_ascii=False, default=str)
            except Exception:
                return str(result)
        

    def _check_call_limit(self):
        """call_count >= max_calls -> raise CallLimitExceeded(mesaj cu limita)."""
        if self.call_count >= self.max_calls:
            raise CallLimitExceeded(
                f"Prea multe apeluri intr-o singura cerere: {self.call_count} >= {self.max_calls}"
            )
>>>>>>> Stashed changes
