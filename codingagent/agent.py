"""(B) Bucla principala: model -> unelte -> model."""

import json

# TODO(B) agent.py -- DONE already: missing ids (_normalize_tool_calls),
# skipped calls get a result (_skip_tool_calls), non-str results (_to_text).
# Remaining:
#
# 1. Errors out of handle_request. CallLimitExceeded + RuntimeError from llm
#    escape now. Agree with A who catches. Option A (recommended), in
#    handle_request wrap the while loop:
#        try:
#            ... while True ...
#        except CallLimitExceeded as exc:
#            self.display.show_error(str(exc))
#            return None
#        except RuntimeError as exc:          # network / bad API reply
#            self.display.show_error(f"Eroare model: {exc}")
#            return None
#        finally:
#            ... summary ...
#    NEVER catch KeyboardInterrupt here -> Repl (A) calls
#    session.rollback_last_turn(). Write this contract on the issue.
#    NOTE: test_call_limit_is_enforced expects raise -> update test if Option A.
#
# 2. User refuses edit/command (D's Approver). Agree with D:
#    a) tool returns "Userul a refuzat ..." string -> nothing to do here, or
#    b) tool raises UserDeclined -> in _dispatch_tool_call, before the generic
#       `except Exception`:
#           except UserDeclined as exc:
#               result = f"Userul a refuzat: {exc}"
#    README requires model receives the refusal.
#
# 3. Summary per request. self.summary accumulates across requests. Ask D for
#    summary.reset(), then first line of handle_request:
#        self.summary.reset()
#
# 4. Remove hasattr(self.display/summary, ...) checks: interfaces are fixed
#    (Display / RunSummary). Call directly, e.g.
#        self.display.show_summary(self.summary.render())
#    Test fakes already have the methods.
#
# 5. Final answer None (model sends no content, no tool calls) -> Repl prints
#    "None". Return `assistant.get("content") or ""`.
#
# 6. System prompt. Write a constant here (or config.py), A passes it to
#    Session(system_prompt=SYSTEM_PROMPT):
#        SYSTEM_PROMPT = (
#            "Esti un agent de programare care lucreaza intr-un singur folder. "
#            "Foloseste uneltele list_files, read_file, apply_patch, run_command. "
#            "Citeste fisierele inainte sa le modifici. Nu iesi din folder. "
#            "Raspunde scurt si spune ce ai modificat."
#        )
#
# 7. max_calls counts model calls AND tool calls (see docstring). OK if team
#    agrees; otherwise count only model calls: drop the check + `+= 1` in the
#    tool loop (then _skip_tool_calls no longer needed). Decide, document.
#
# 8. Optional: take max_calls from config (config.max_calls) when A wires it.


class CallLimitExceeded(Exception):
    pass


class Agent:
    """Ruleaza o cerere: intreaba modelul, executa uneltele cerute, repeta.

    `max_calls` numara atat apelurile catre model cat si apelurile de unelte
    dintr-o singura cerere.
    """

    def __init__(self, llm, tools, session, display, summary, max_calls=20):
        self.llm = llm
        self.tools = tools
        self.session = session
        self.display = display
        self.summary = summary
        self.max_calls = max_calls
        self.call_count = 0

    def handle_request(self, user_input):
        self.call_count = 0
        self.session.add_user_message(user_input)

        try:
            while True:
                assistant = self._step()
                tool_calls = assistant.get("tool_calls") or []

                if not tool_calls:
                    return assistant.get("content")

                for index, tool_call in enumerate(tool_calls):
                    try:
                        self._check_call_limit()
                    except CallLimitExceeded:
                        # Fiecare tool_call trebuie sa aiba un raspuns in sesiune,
                        # altfel API-ul refuza urmatoarea cerere.
                        self._skip_tool_calls(tool_calls[index:])
                        raise
                    self._dispatch_tool_call(tool_call)
                    self.call_count += 1
        finally:
            if hasattr(self.summary, "render"):
                rendered = self.summary.render()
                if hasattr(self.display, "show_summary"):
                    self.display.show_summary(rendered)

    def _step(self):
        self._check_call_limit()
        response = self.llm.chat(
            self.session.get_messages(),
            tools=self.tools.schemas(),
        )
        self.call_count += 1

        content = response.get("content")
        tool_calls = self._normalize_tool_calls(response.get("tool_calls") or [])
        response = {**response, "tool_calls": tool_calls}

        self.session.add_assistant_message(content, tool_calls)

        if content and hasattr(self.display, "show_assistant"):
            self.display.show_assistant(content)

        return response

    def _normalize_tool_calls(self, tool_calls):
        """Aduce tool_calls la formatul OpenAI si da un id celor care nu au.

        Unele modele locale nu trimit `id`; fara el rezultatul uneltei nu poate
        fi legat de apel si modelul nu il vede.
        """
        normalized = []
        for index, tool_call in enumerate(tool_calls):
            if not isinstance(tool_call, dict):
                function = getattr(tool_call, "function", None)
                tool_call = {
                    "id": getattr(tool_call, "id", None),
                    "type": "function",
                    "function": {
                        "name": getattr(function, "name", None),
                        "arguments": getattr(function, "arguments", {}),
                    },
                }
            else:
                tool_call = dict(tool_call)
                if "function" not in tool_call:
                    tool_call["function"] = {
                        "name": tool_call.pop("name", None),
                        "arguments": tool_call.pop("arguments", {}),
                    }
                tool_call.setdefault("type", "function")
            if not tool_call.get("id"):
                tool_call["id"] = f"call_{self.call_count}_{index}"
            normalized.append(tool_call)
        return normalized

    def _dispatch_tool_call(self, tool_call):
        function = tool_call.get("function") or {}
        name = function.get("name")
        arguments = function.get("arguments", {})
        tool_call_id = tool_call.get("id")

        if isinstance(arguments, str):
            try:
                arguments = json.loads(arguments) if arguments.strip() else {}
            except json.JSONDecodeError as exc:
                result = f"Argumente JSON invalide: {exc}"
                self._send_result(name, tool_call_id, result)
                return result

        if not isinstance(arguments, dict):
            result = "Argumentele trebuie sa fie un obiect JSON"
            self._send_result(name, tool_call_id, result)
            return result

        if hasattr(self.display, "show_tool_call"):
            self.display.show_tool_call(name, arguments)

        try:
            result = self.tools.execute(name, arguments)
        except Exception as exc:  # noqa: BLE001 - orice eroare ajunge la model
            result = f"Eroare la rularea uneltei {name}: {exc}"

        result = self._to_text(result)
        self._send_result(name, tool_call_id, result)
        return result

    def _send_result(self, name, tool_call_id, result):
        if hasattr(self.display, "show_tool_result"):
            self.display.show_tool_result(name, result)
        self.session.add_tool_result(tool_call_id, result)

    def _skip_tool_calls(self, tool_calls):
        for tool_call in tool_calls:
            self.session.add_tool_result(
                tool_call.get("id"),
                f"Nu s-a rulat: limita de {self.max_calls} apeluri a fost atinsa",
            )

    @staticmethod
    def _to_text(result):
        """APIul accepta doar text in mesajele de tip tool."""
        if result is None:
            return ""
        if isinstance(result, str):
            return result
        if hasattr(result, "__dict__") and not isinstance(result, type):
            result = vars(result)
        try:
            return json.dumps(result, ensure_ascii=False, default=str)
        except (TypeError, ValueError):
            return str(result)

    def _check_call_limit(self):
        if self.call_count >= self.max_calls:
            raise CallLimitExceeded(
                f"Limita de {self.max_calls} apeluri pe cerere a fost atinsa"
            )
