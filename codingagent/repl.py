class Repl:
    def __init__(self, agent, session, display, input_fn=input, output_fn=print):
        self._agent = agent
        self._session = session
        self._display = display
        self._input = input_fn
        self._output = output_fn

    def run(self):
        self.print_welcome()
        while True:
            text = self.read_input()
            if text is None:
                break
            if text == "/exit":
                break
            if text == "":
                continue
            before = len(self._session)
            try:
                self._agent.handle_request(text)
            except KeyboardInterrupt:
                self.handle_interrupt(before)
            except Exception as error:  # noqa: BLE001 - REPL-ul nu trebuie sa moara
                self._output(f"Error: {error}")
                self.handle_interrupt(before)

    def read_input(self):
        try:
            return self._input("> ").strip()
        except EOFError:
            return
        except KeyboardInterrupt:
            self._output("Press Ctrl+D or /exit to exit")
            return ""

    def handle_interrupt(self, before):
        self._output("Request stopped")
        if len(self._session) > before:
            self._session.rollback_last_turn()

    def print_welcome(self):
        self._output("Hello!\nWrite /exit to exit")
