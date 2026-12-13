import pathlib
import stat
import subprocess
import sys

from local_doc import cmd_start_app_example
from local_test.fat_mocked_helper import run_primer_main
from local_test.integrated_helper import (
    create_conf_client_file,
    create_conf_env_file,
    create_conf_primer_file,
    create_plain_proto_kernel,
    create_test_pyproject_toml,
    switch_to_ref_root_abs_path,
    test_pyproject_src_dir_rel_path,
    test_python_version,
)
from protoprimer.primer_kernel import (
    _ConfConstClient,
    _ConfConstGeneral,
    _ConfConstInput,
    _ConfConstPrimer,
    _EntryFunc,
    _ExecOperation,
    _SyntaxArg,
    _VenvDriverPip,
    _generate_entry_script_content,
)


def test_start_app_from_env_default(tmp_path: pathlib.Path):
    """
    *   Boot env without args -> picks `_ConfConstClient.common_env_name` as configured.
    *   Start app -> picks `_ConfConstClient.common_env_name` as specified.
    """

    # given:

    ref_root_abs_path = switch_to_ref_root_abs_path(tmp_path)

    # === create `_ConfLeap.leap_primer`

    proto_kernel_dir_abs_path = ref_root_abs_path / _ConfConstInput.default_proto_conf_dir_rel_path
    proto_kernel_abs_path: pathlib.Path = create_plain_proto_kernel(proto_kernel_dir_abs_path)
    create_conf_primer_file(
        ref_root_abs_path,
        proto_kernel_dir_abs_path,
    )

    # An arbitrary venv to start from:
    arbitrary_venv_dir = ref_root_abs_path / "arbitrary_venv"
    venv_driver = _VenvDriverPip(
        test_python_version,
        sys.executable,
        str(arbitrary_venv_dir),
        # A throwaway starting `venv` not matching `test_python_version`:
        enforce_version_match=False,
    )
    venv_driver.create_venv(str(arbitrary_venv_dir), "")
    arbitrary_venv_python = arbitrary_venv_dir / _ConfConstGeneral.file_rel_path_venv_python

    # === create `pyproject.toml`

    project_dir_abs_path = ref_root_abs_path / test_pyproject_src_dir_rel_path
    create_test_pyproject_toml(project_dir_abs_path)

    # === create `_ConfLeap.leap_env` / `_ConfConstClient.common_env_name`

    common_env_dir_name = _ConfConstClient.common_env_name
    common_env_dir_abs_path = ref_root_abs_path / common_env_dir_name
    default_venv_rel_path = "venv_default"
    create_conf_env_file(
        ref_root_abs_path,
        common_env_dir_abs_path,
        project_dir_abs_path,
        venv_dir_rel_path=default_venv_rel_path,
    )

    # === create `_ConfLeap.leap_env` / `special_env`

    special_env_dir_name = "special_env"
    special_env_dir_abs_path = ref_root_abs_path / special_env_dir_name
    special_venv_rel_path = "venv_special"
    create_conf_env_file(
        ref_root_abs_path,
        special_env_dir_abs_path,
        project_dir_abs_path,
        venv_dir_rel_path=special_venv_rel_path,
    )

    # === create `_ConfLeap.leap_client` / `_ConfConstClient.common_env_name`

    conf_client_dir_abs_path = ref_root_abs_path / _ConfConstPrimer.default_client_conf_dir_rel_path

    create_conf_client_file(
        ref_root_abs_path,
        conf_client_dir_abs_path,
        common_env_dir_abs_path,
        project_dir_abs_path,
    )

    # ===

    default_venv_abs_path = ref_root_abs_path / default_venv_rel_path
    special_venv_abs_path = ref_root_abs_path / special_venv_rel_path

    # === create `start_app` entry script

    start_app_script_abs_path = ref_root_abs_path / "start_app"
    start_app_script_content = _generate_entry_script_content(
        _EntryFunc.func_start_app.value,
        str(proto_kernel_abs_path),
        str(start_app_script_abs_path),
        f"{cmd_start_app_example.__name__}",
        f"{cmd_start_app_example.custom_start_app_main.__name__}",
        {},
    )
    with open(start_app_script_abs_path, "w", encoding=_ConfConstGeneral.encoding_text, newline=_ConfConstGeneral.text_eol) as f:
        f.write(start_app_script_content)
    start_app_script_abs_path.chmod(start_app_script_abs_path.stat().st_mode | stat.S_IEXEC)

    # when:
    # bootstrap with `_ConfConstClient.common_env_name`

    run_primer_main(
        [
            str(proto_kernel_abs_path),
            _SyntaxArg.arg_v,
            _SyntaxArg.arg_v,
        ]
    )

    # then:
    # assert `_ConfConstClient.common_env_name` created

    assert default_venv_abs_path.exists()
    assert not special_venv_abs_path.exists()

    # when:
    # start without args

    # === run `start_app`
    # See FT_75_87_82_46.entry_script.md

    command_args_start_app = [
        str(arbitrary_venv_python),
        str(start_app_script_abs_path),
    ]

    # when:
    sub_proc_start_app = subprocess.run(
        command_args_start_app,
        capture_output=True,
        text=True,
        check=True,
    )

    # then:
    assert "Hello, world!" in sub_proc_start_app.stdout


def test_app_started_from_env_special(tmp_path: pathlib.Path):
    """
    *   Boot with override `_SyntaxArg.arg_env` -> picks `special_env` as specified.
    *   Start app -> still picks `special_env` as configured (not `_ConfConstClient.common_env_name`).
    """

    # given:

    ref_root_abs_path = switch_to_ref_root_abs_path(tmp_path)

    # === create `_ConfLeap.leap_primer`

    proto_kernel_dir_abs_path = ref_root_abs_path / _ConfConstInput.default_proto_conf_dir_rel_path
    proto_kernel_abs_path: pathlib.Path = create_plain_proto_kernel(proto_kernel_dir_abs_path)
    create_conf_primer_file(
        ref_root_abs_path,
        proto_kernel_dir_abs_path,
    )

    # An arbitrary venv to start from:
    arbitrary_venv_dir = ref_root_abs_path / "arbitrary_venv"
    venv_driver = _VenvDriverPip(
        test_python_version,
        sys.executable,
        str(arbitrary_venv_dir),
        # A throwaway starting `venv` not matching `test_python_version`:
        enforce_version_match=False,
    )
    venv_driver.create_venv(str(arbitrary_venv_dir), "")
    arbitrary_venv_python = arbitrary_venv_dir / _ConfConstGeneral.file_rel_path_venv_python

    # === create `pyproject.toml`

    project_dir_abs_path = ref_root_abs_path / test_pyproject_src_dir_rel_path
    create_test_pyproject_toml(project_dir_abs_path)

    # === create `_ConfLeap.leap_env` / `special_env`

    special_env_dir_name = "special_env"
    special_env_dir_abs_path = ref_root_abs_path / special_env_dir_name
    special_venv_rel_path = "venv_special"
    create_conf_env_file(
        ref_root_abs_path,
        special_env_dir_abs_path,
        project_dir_abs_path,
        venv_dir_rel_path=special_venv_rel_path,
    )

    # === create `_ConfLeap.leap_env` / `_ConfConstClient.common_env_name`

    common_env_dir_name = _ConfConstClient.common_env_name
    common_env_dir_abs_path = ref_root_abs_path / common_env_dir_name
    default_venv_rel_path = "venv_default"
    create_conf_env_file(
        ref_root_abs_path,
        common_env_dir_abs_path,
        project_dir_abs_path,
        venv_dir_rel_path=default_venv_rel_path,
    )

    # === create `_ConfLeap.leap_client` / `special_env`

    conf_client_dir_abs_path = ref_root_abs_path / _ConfConstPrimer.default_client_conf_dir_rel_path

    create_conf_client_file(
        ref_root_abs_path,
        conf_client_dir_abs_path,
        special_env_dir_abs_path,
        project_dir_abs_path,
    )

    # ===

    default_venv_abs_path = ref_root_abs_path / default_venv_rel_path
    special_venv_abs_path = ref_root_abs_path / special_venv_rel_path

    # === create `start_app` entry script

    start_app_script_abs_path = ref_root_abs_path / "start_app"
    start_app_script_content = _generate_entry_script_content(
        _EntryFunc.func_start_app.value,
        str(proto_kernel_abs_path),
        str(start_app_script_abs_path),
        f"{cmd_start_app_example.__name__}",
        f"{cmd_start_app_example.custom_start_app_main.__name__}",
        {},
    )
    with open(start_app_script_abs_path, "w", encoding=_ConfConstGeneral.encoding_text, newline=_ConfConstGeneral.text_eol) as f:
        f.write(start_app_script_content)
    start_app_script_abs_path.chmod(start_app_script_abs_path.stat().st_mode | stat.S_IEXEC)

    # when:
    # bootstrap with `special_env`

    run_primer_main(
        [
            str(proto_kernel_abs_path),
            _SyntaxArg.arg_v,
            _SyntaxArg.arg_v,
            _ExecOperation.op_boot.value,
            _SyntaxArg.arg_env,
            special_env_dir_name,
        ]
    )

    # then:
    # assert `special_env` created

    assert not default_venv_abs_path.exists()
    assert special_venv_abs_path.exists()

    # when:
    # start without args

    # === run `start_app`
    # See FT_75_87_82_46.entry_script.md

    command_args_start_app = [
        str(arbitrary_venv_python),
        str(start_app_script_abs_path),
    ]

    # when:
    sub_proc_start_app = subprocess.run(
        command_args_start_app,
        capture_output=True,
        text=True,
        check=True,
    )

    # then:
    assert "Hello, world!" in sub_proc_start_app.stdout


def test_app_started_with_pointer_to_env_special_but_config_to_env_common(
    tmp_path: pathlib.Path,
):
    """
    *   Bootstrap with override `_SyntaxArg.arg_env` -> picks `special_env` as specified.
    *   Change config to use `_ConfConstClient.common_env_name` as default.
    *   Start app -> still picks `special_env` as set by the pointer file.
    """

    # given:

    ref_root_abs_path = switch_to_ref_root_abs_path(tmp_path)

    # === create `_ConfLeap.leap_primer`

    proto_kernel_dir_abs_path = ref_root_abs_path / _ConfConstInput.default_proto_conf_dir_rel_path
    proto_kernel_abs_path: pathlib.Path = create_plain_proto_kernel(proto_kernel_dir_abs_path)
    create_conf_primer_file(
        ref_root_abs_path,
        proto_kernel_dir_abs_path,
    )

    # An arbitrary venv to start from:
    arbitrary_venv_dir = ref_root_abs_path / "arbitrary_venv"
    venv_driver = _VenvDriverPip(
        test_python_version,
        sys.executable,
        str(arbitrary_venv_dir),
        # A throwaway starting `venv` not matching `test_python_version`:
        enforce_version_match=False,
    )
    venv_driver.create_venv(str(arbitrary_venv_dir), "")
    arbitrary_venv_python = arbitrary_venv_dir / _ConfConstGeneral.file_rel_path_venv_python

    # === create `pyproject.toml`

    project_dir_abs_path = ref_root_abs_path / test_pyproject_src_dir_rel_path
    create_test_pyproject_toml(project_dir_abs_path)

    # === create `_ConfLeap.leap_env` / `special_env`

    special_env_dir_name = "special_env"
    special_env_dir_abs_path = ref_root_abs_path / special_env_dir_name
    special_venv_rel_path = "venv_special"
    create_conf_env_file(
        ref_root_abs_path,
        special_env_dir_abs_path,
        project_dir_abs_path,
        venv_dir_rel_path=special_venv_rel_path,
    )

    # === create `_ConfLeap.leap_env` / `_ConfConstClient.common_env_name`

    common_env_dir_name = _ConfConstClient.common_env_name
    common_env_dir_abs_path = ref_root_abs_path / common_env_dir_name
    default_venv_rel_path = "venv_default"
    create_conf_env_file(
        ref_root_abs_path,
        common_env_dir_abs_path,
        project_dir_abs_path,
        venv_dir_rel_path=default_venv_rel_path,
    )

    # === create `_ConfLeap.leap_client` / `special_env`

    conf_client_dir_abs_path = ref_root_abs_path / _ConfConstPrimer.default_client_conf_dir_rel_path

    create_conf_client_file(
        ref_root_abs_path,
        conf_client_dir_abs_path,
        special_env_dir_abs_path,
        project_dir_abs_path,
    )

    # ===

    default_venv_abs_path = ref_root_abs_path / default_venv_rel_path
    special_venv_abs_path = ref_root_abs_path / special_venv_rel_path

    # === create `start_app` entry script

    start_app_script_abs_path = ref_root_abs_path / "start_app"
    start_app_script_content = _generate_entry_script_content(
        _EntryFunc.func_start_app.value,
        str(proto_kernel_abs_path),
        str(start_app_script_abs_path),
        f"{cmd_start_app_example.__name__}",
        f"{cmd_start_app_example.custom_start_app_main.__name__}",
        {},
    )
    with open(start_app_script_abs_path, "w", encoding=_ConfConstGeneral.encoding_text, newline=_ConfConstGeneral.text_eol) as f:
        f.write(start_app_script_content)
    start_app_script_abs_path.chmod(start_app_script_abs_path.stat().st_mode | stat.S_IEXEC)

    # when:
    # bootstrap with `special_env`

    run_primer_main(
        [
            str(proto_kernel_abs_path),
            _SyntaxArg.arg_v,
            _SyntaxArg.arg_v,
            _ExecOperation.op_boot.value,
            _SyntaxArg.arg_env,
            special_env_dir_name,
        ]
    )

    # then:
    # assert `special_env` created

    assert not default_venv_abs_path.exists()
    assert special_venv_abs_path.exists()

    # given:
    # switch config from `env_special` to `_ConfConstClient.common_env_name`

    create_conf_client_file(
        ref_root_abs_path,
        conf_client_dir_abs_path,
        common_env_dir_abs_path,
        project_dir_abs_path,
    )

    # when:
    # start without args

    # === run `start_app`
    # See FT_75_87_82_46.entry_script.md

    command_args_start_app = [
        str(arbitrary_venv_python),
        str(start_app_script_abs_path),
    ]

    # when:
    sub_proc_start_app = subprocess.run(
        command_args_start_app,
        capture_output=True,
        text=True,
        check=True,
    )

    # then:
    assert "Hello, world!" in sub_proc_start_app.stdout
