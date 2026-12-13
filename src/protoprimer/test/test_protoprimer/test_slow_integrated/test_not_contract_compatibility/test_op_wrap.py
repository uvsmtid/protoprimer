import os
import pathlib
import stat

from local_test.case_condition import requires_posix
from local_test.fat_mocked_helper import run_primer_main
from local_test.integrated_helper import (
    create_plain_proto_kernel,
    switch_to_ref_root_abs_path,
)
from local_test.name_assertion import (
    assert_test_func_name_embeds_str,
    assert_test_module_name_embeds_str,
)
from protoprimer.primer_kernel import (
    _ConfConstGeneral,
    _EntryFunc,
    _ExecOperation,
    _SyntaxArg,
    _generate_entry_script_content,
    _get_target_platform,
)


def test_relationship():
    assert_test_module_name_embeds_str(_ExecOperation.op_wrap.value)


def _wrap_and_assert(
    tmp_path: pathlib.Path,
    entry_func: _EntryFunc,
):
    # given:

    ref_root_abs_path = switch_to_ref_root_abs_path(tmp_path)
    proto_kernel_abs_path = create_plain_proto_kernel(ref_root_abs_path)

    entry_script_abs_path = ref_root_abs_path / "cmd" / "some_app"
    entry_script_abs_path.parent.mkdir(parents=True)

    main_func = "some_app:some_main"

    # when:

    run_primer_main(
        [
            str(proto_kernel_abs_path),
            _ExecOperation.op_wrap.value,
            entry_func.value,
            _SyntaxArg.arg_entry_script_path,
            str(entry_script_abs_path),
            _SyntaxArg.arg_main_func,
            main_func,
        ]
    )

    # then:

    assert entry_script_abs_path.is_file()

    # FT_06_21_47_71.windows_support.md:
    # Windows has no execute permission bit.
    if _get_target_platform().is_posix():
        assert os.stat(entry_script_abs_path).st_mode & stat.S_IXUSR

    expected_content = _generate_entry_script_content(
        entry_func.value,
        str(proto_kernel_abs_path),
        str(entry_script_abs_path),
        "some_app",
        "some_main",
    )
    assert entry_script_abs_path.read_text(encoding=_ConfConstGeneral.encoding_text) == expected_content


@requires_posix
def test_wrap_boot_env(tmp_path: pathlib.Path):

    assert_test_func_name_embeds_str(_EntryFunc.func_boot_env.value)

    _wrap_and_assert(tmp_path, _EntryFunc.func_boot_env)


@requires_posix
def test_wrap_start_app(tmp_path: pathlib.Path):

    assert_test_func_name_embeds_str(_EntryFunc.func_start_app.value)

    _wrap_and_assert(tmp_path, _EntryFunc.func_start_app)


@requires_posix
def test_wrap_boot_env_without_main_func(tmp_path: pathlib.Path):

    assert_test_func_name_embeds_str(_EntryFunc.func_boot_env.value)

    # given:

    ref_root_abs_path = switch_to_ref_root_abs_path(tmp_path)
    proto_kernel_abs_path = create_plain_proto_kernel(ref_root_abs_path)

    entry_script_abs_path = ref_root_abs_path / "prime"

    # when:

    run_primer_main(
        [
            str(proto_kernel_abs_path),
            _ExecOperation.op_wrap.value,
            _EntryFunc.func_boot_env.value,
            _SyntaxArg.arg_entry_script_path,
            str(entry_script_abs_path),
        ]
    )

    # then:

    assert entry_script_abs_path.is_file()

    # FT_06_21_47_71.windows_support.md:
    # Windows has no execute permission bit.
    if _get_target_platform().is_posix():
        assert os.stat(entry_script_abs_path).st_mode & stat.S_IXUSR

    expected_content = _generate_entry_script_content(
        _EntryFunc.func_boot_env.value,
        str(proto_kernel_abs_path),
        str(entry_script_abs_path),
        None,
        None,
    )
    assert entry_script_abs_path.read_text(encoding=_ConfConstGeneral.encoding_text) == expected_content
