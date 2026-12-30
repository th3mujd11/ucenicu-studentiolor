from codingagent.repl import Repl
from codingagent.session import Session


class FakeAgent:
    def __init__(self):
        self.request = []

    def handle_request(self, text):
        self.request.append(text)


class FakeAgent2:
    def __init__(self, session, add_messages):
        self.session = session
        self.add_messages = add_messages

    def handle_request(self, text):
        if self.add_messages:
            self.session.add_user_message(text)
            self.session.add_assistant_message("nu ma")
        raise KeyboardInterrupt


class FakeAgent3:
    def __init__(self, session):
        self.session = session

    def handle_request(self, text):
        self.session.add_user_message(text)
        self.session.add_assistant_message("nu ma")
        raise RuntimeError("model down")


def fake_input(prompt):
    raise EOFError


calls = []


def fake_input2(prompt):
    calls.append(1)
    if len(calls) == 1:
        raise KeyboardInterrupt
    return "/exit"


def test_welcome():
    lista = []
    repl = Repl(None, None, None, output_fn=lista.append)
    repl.print_welcome()
    assert "/exit" in lista[0]


def test_input():
    repl = Repl(None, None, None, input_fn=lambda prompt: " nu ma iei")
    assert repl.read_input() == "nu ma iei"


def test_fake_agent():
    agent = FakeAgent()
    it = iter(["visul tau", "", "/exit"])
    repl = Repl(
        agent,
        Session(),
        None,
        input_fn=lambda prompt: next(it),
        output_fn=lambda text: None,
    )
    repl.run()
    assert agent.request == ["visul tau"]


def test_error():
    agent = FakeAgent()
    repl = Repl(agent, None, None, input_fn=fake_input, output_fn=lambda text: None)
    repl.run()
    assert agent.request == []


def test_erorr2():
    output = []
    repl = Repl(None, None, None, input_fn=fake_input2, output_fn=output.append)
    repl.run()
    assert len(calls) == 2
    assert any("Ctrl+D" in line for line in output)


def test_interrupt():
    session = Session()
    agent = FakeAgent2(session, True)
    it = iter(["si dragostea din tei", "/exit"])
    repl = Repl(
        agent,
        session,
        None,
        input_fn=lambda prompt: next(it),
        output_fn=lambda text: None,
    )
    repl.run()
    assert len(session) == 0


def test_error2():
    output = []
    session = Session()
    agent = FakeAgent3(session)
    it = iter(["mi-amintesc", "/exit"])
    repl = Repl(
        agent, session, None, input_fn=lambda prompt: next(it), output_fn=output.append
    )
    repl.run()
    assert len(session) == 0
    assert any("model down" in line for line in output)
