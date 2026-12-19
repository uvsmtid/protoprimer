import os

import pytest

from local_test.name_assertion import assert_test_module_name_embeds_str
from protoprimer.primer_kernel import (
    _compose_local_conf_pointer_abs_path,
    ConfField,
)

_ref_root = os.path.abspath(os.sep + "ref_root")


def test_relationship():
    assert_test_module_name_embeds_str(
        _compose_local_conf_pointer_abs_path.__name__,
    )


def test_pointer_is_relative_to_ref_root():
    # when:
    result = _compose_local_conf_pointer_abs_path(
        _ref_root,
        {ConfField.field_local_conf_pointer_rel_path.value: "lconf"},
    )

    # then:
    assert result == os.path.join(_ref_root, "lconf")


def test_pointer_can_be_nested():
    # when:
    result = _compose_local_conf_pointer_abs_path(
        _ref_root,
        {ConfField.field_local_conf_pointer_rel_path.value: os.path.join("conf", "env")},
    )

    # then:
    assert result == os.path.join(_ref_root, "conf", "env")


def test_none_when_pointer_is_not_configured():
    # when:
    result = _compose_local_conf_pointer_abs_path(_ref_root, {})

    # then: there is nothing to persist the env in
    assert result is None


def test_failure_when_pointer_path_is_absolute():
    # when:
    with pytest.raises(AssertionError) as exc_info:
        _compose_local_conf_pointer_abs_path(
            _ref_root,
            {ConfField.field_local_conf_pointer_rel_path.value: os.path.abspath(os.sep + "abs_lconf")},
        )

    # then:
    assert "cannot be absolute" in str(exc_info.value)
