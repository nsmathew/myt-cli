"""Group and tag suggestions in the interactive input."""

import shlex

import pytest
from prompt_toolkit.completion import CompleteEvent
from prompt_toolkit.document import Document

from src.mytcli.completer import MytCompleter
from src.mytcli.shorthand import expand_shorthand


@pytest.fixture
def completer():
    instance = MytCompleter()
    instance._groups_cache = ["Home", "Home.Office", "Work"]
    instance._tags_cache = ["urgent", "urgent-call", "shopping"]
    return instance


def suggestions(completer, text):
    document = Document(text)
    completions = completer.get_completions(document, CompleteEvent())
    return [text[:len(text) + item.start_position] + item.text
            for item in completions]


@pytest.mark.parametrize("command, expected", [
    ('add "Files" +wrok', 'add "Files" +Work'),
    ("modify id:1 -gr home.ofice", "modify id:1 -gr Home.Office"),
    ("add --group Hmoe", "add --group Home"),
    ("add #urgnet", "add #urgent"),
    ("add --tag shoping", "add --tag shopping"),
    ("modify id:1 -tg shopping,-urgnet", "modify id:1 -tg shopping,-urgent"),
    ("add #shopping,urgnet", "add #shopping,urgent"),
])
def test_typo_suggestions(completer, command, expected):
    assert suggestions(completer, command) == [expected]


@pytest.mark.parametrize("command, args", [
    ('add -gr "Wrok"', ["add", "-gr", "Work"]),
    ('add +"Home Ofice"', ["add", "-gr", "Home Office"]),
    ('add +Hom', ["add", "-gr", "Home Office"]),
    ("add --tag 'urgnet'", ["add", "--tag", "urgent"]),
    ('add #"shopping,urgnet"', ["add", "-tg", "shopping,urgent"]),
])
def test_accepting_suggestion_preserves_arguments(completer, command, args):
    completer._groups_cache = ["Home Office", "Work"]
    [completed] = suggestions(completer, command)
    assert shlex.split(expand_shorthand(completed)) == args


def test_prefix_matches_keep_their_order(completer):
    assert suggestions(completer, "add #Urg") == [
        "add #urgent", "add #urgent-call"
    ]


def test_unrelated_input_is_left_alone(completer):
    assert suggestions(completer, "add +Zoo") == []
    assert suggestions(completer, "add #x") == []


def test_typo_suggestions_are_limited(completer):
    completer._tags_cache = ["book1", "book2", "book3", "book4"]
    assert len(suggestions(completer, "add #book5")) == 3


def test_clear_value_is_not_corrected(completer):
    completer._tags_cache = ["cllr"]
    assert suggestions(completer, "modify id:1 -tg clr") == []
