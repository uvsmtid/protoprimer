import re
import warnings

from local_test import encoding_guard
from local_test.encoding_guard import compose_filter_warnings
from local_test.name_assertion import assert_test_module_name_embeds_another_module_name


def test_relationship():
    assert_test_module_name_embeds_another_module_name(
        encoding_guard.__name__,
    )


def test_compose_filter_warnings_puts_error_first():

    # when:

    filter_lines = compose_filter_warnings(["some_pkg"], ["some message"])

    # then:

    assert filter_lines == [
        "error::EncodingWarning",
        r"ignore::EncodingWarning:some_pkg(\.|$)",
        "ignore:some message:EncodingWarning",
    ]


def test_default_message_pattern_matches_subprocess_but_not_open():

    # given:

    (subprocess_message_pattern,) = encoding_guard.ignored_message_patterns

    # then:

    assert re.match(subprocess_message_pattern, "'encoding' argument not specified.")
    assert not re.match(subprocess_message_pattern, "'encoding' argument not specified")
