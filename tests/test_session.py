from codingagent.session import Session


def test_user_messages():
    session = Session()
    session.add_user_message("Alo")
    assert session.get_messages()[0]["content"] == "Alo"


def test_assistant_messages1():
    session = Session()
    session.add_assistant_message("salut", 1)
    assert session.get_messages()[0]["content"] == "salut"
    assert session.get_messages()[0]["tool_calls"] == 1


def test_assistant_messages2():
    session = Session()
    session.add_assistant_message("sunt eu")
    assert session.get_messages()[0]["content"] == "sunt eu"


def test_tool_results():
    session = Session()
    session.add_tool_result(1, "un haiduc")
    assert session.get_messages()[0]["tool_call_id"] == 1
    assert session.get_messages()[0]["content"] == "un haiduc"


def test_clear_messages():
    session = Session()
    session.add_user_message("Si te rog")
    assert session.get_messages()[0]["content"] == "Si te rog"
    session.clear()
    assert session.get_messages() == []


def test_len():
    session = Session()
    session.add_user_message("iubirea mea")
    session.add_user_message("premeste fericirea")
    assert len(session.get_messages()) == 2


def test_get_message1():
    session = Session("Alo")
    session.add_user_message("Alo")
    assert session.get_messages()[0]["role"] == "system"
    assert session.get_messages()[1]["role"] == "user"
    assert len(session.get_messages()) == 2


def test_get_message2():
    session = Session()
    session.add_user_message("sunt eu")
    assert session.get_messages()[0]["role"] == "user"
    assert len(session.get_messages()) == 1


def test_rollback1():
    session = Session()
    assert session.rollback_last_turn() == False


def test_rollback2():
    session = Session()
    session.add_user_message("Picasso")
    session.add_assistant_message("Ti-am dat bib")
    assert session.rollback_last_turn() == True
    assert len(session.get_messages()) == 0


def test_rollback3():
    session = Session()
    session.add_user_message("Si sunt voinic")
    session.add_assistant_message("Dar sa stii", 1)
    session.add_tool_result(2, "nu-ti cer")
    assert session.rollback_last_turn() == True
    assert len(session.get_messages()) == 0


def test_rollback4():
    session = Session()
    session.add_user_message("nimic")
    session.add_assistant_message("vrei", 1)
    session.add_user_message("sa pleci")
    session.add_tool_result(2, "dar")
    assert session.rollback_last_turn() == True
    assert len(session.get_messages()) == 2


def test_rollback5():
    session = Session()
    session.add_assistant_message("nu ma", 1)
    session.add_tool_result(2, "nu ma iei")
    assert session.rollback_last_turn() == False


def test_rollback6():
    session = Session("nu ma")
    session.add_user_message("nu ma")
    session.add_assistant_message("nu ma iei")
    assert session.rollback_last_turn() == True
    assert len(session.get_messages()) == 1
