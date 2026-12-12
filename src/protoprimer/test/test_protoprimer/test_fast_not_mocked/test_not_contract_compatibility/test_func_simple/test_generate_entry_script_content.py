import os
from unittest.mock import patch

from local_test.name_assertion import assert_test_module_name_embeds_str
from protoprimer.primer_kernel import (
    _ConfConstGeneral,
    _EntryFunc,
    _generate_entry_script_content,
)


def test_relationship():
    assert_test_module_name_embeds_str(_generate_entry_script_content.__name__)


def test_generate_entry_script_content_no_env_vars():

    # given:

    module_name = "my_module"
    func_name = "my_func"

    # when:

    generated_content = _generate_entry_script_content(
        _EntryFunc.func_boot_env.value,
        "/dummy/path/proto_kernel.py",
        "/dummy/path/entry.py",
        module_name,
        func_name,
    )

    # then:

    assert 'os.environ["' not in generated_content


def test_generate_entry_script_content_with_env_vars():

    # given:

    module_name = "my_module"
    func_name = "my_func"
    env_vars = {"MY_VAR": "my_value"}

    # when:

    generated_content = _generate_entry_script_content(
        _EntryFunc.func_boot_env.value,
        "/dummy/path/proto_kernel.py",
        "/dummy/path/entry.py",
        module_name,
        func_name,
        env_vars,
    )

    # then:

    assert '    os.environ["MY_VAR"] = "my_value"' in generated_content
    assert '     os.environ["MY_VAR"] = "my_value"' not in generated_content


def test_generate_entry_script_content_empty_main_func():

    # given:

    # FT_21_75_54_18.instant_scenario.md: no DAG extension:
    module_name = None
    func_name = None

    # when:

    generated_content = _generate_entry_script_content(
        _EntryFunc.func_boot_env.value,
        "/dummy/path/proto_kernel.py",
        "/dummy/path/entry.py",
        module_name,
        func_name,
    )

    # then:

    assert f'proto_kernel.{_EntryFunc.func_boot_env.value}("{_ConfConstGeneral.default_proto_main}")' in generated_content
    assert "None" not in generated_content.split("if __name__", 1)[1]


def test_generate_entry_script_content_renders_rel_path_with_slash():

    # given:

    native_rel_path = os.sep.join(["..", "dummy", "proto_kernel.py"])

    # when:

    with patch("os.path.relpath", return_value=native_rel_path):
        generated_content = _generate_entry_script_content(
            _EntryFunc.func_boot_env.value,
            "/dummy/path/proto_kernel.py",
            "/dummy/path/entry.py",
            "my_module",
            "my_func",
        )

    # then:

    assert "../dummy/proto_kernel.py" in generated_content
