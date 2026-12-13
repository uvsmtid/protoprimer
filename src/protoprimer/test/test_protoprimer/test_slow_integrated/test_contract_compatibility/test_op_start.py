import subprocess
from pathlib import Path

from local_doc import cmd_start_app_example
from local_repo.sub_proc_util import get_command_output
from local_test.script_helper import script_args, venv_pip_name
from local_test.fat_mocked_helper import run_primer_main
from local_test.integrated_helper import (
    create_conf_client_file,
    create_conf_env_file,
    create_conf_primer_file,
    create_max_leaps_shape,
    create_plain_proto_kernel,
    create_test_pyproject_toml,
    switch_to_ref_root_abs_path,
    test_pyproject_src_dir_rel_path,
)
from local_test.name_assertion import (
    assert_test_func_name_embeds_str,
    assert_test_module_name_embeds_str,
)
from local_test.package_version_verifier import extract_package_version
from protoprimer.primer_kernel import (
    _ConfConstClient,
    _ConfConstEnv,
    _ConfConstGeneral,
    _ConfConstInput,
    _ConfConstPrimer,
    _ExecOperation,
)

start_app_example_main_func = f"{cmd_start_app_example.__name__}:{cmd_start_app_example.custom_start_app_main.__name__}"


def test_relationship():
    assert_test_module_name_embeds_str(_ExecOperation.op_start.value)


def test_start_requires_boot_first(tmp_path: Path):
    """
    `_ExecOperation.op_start` is a fast path (like `_ExecOperation.op_shell`):
    unlike `boot`, it must not create `venv` itself.
    """

    assert_test_func_name_embeds_str(_ExecOperation.op_start.value)

    # given:

    (
        proto_kernel_abs_path,
        ref_root_abs_path,
        project_dir_abs_path,
    ) = create_max_leaps_shape(tmp_path)

    # when:
    # `venv` was never created (`boot` was never run):

    sub_proc = subprocess.run(
        script_args(
            [
                str(proto_kernel_abs_path),
                _ExecOperation.op_start.value,
                start_app_example_main_func,
            ]
        ),
        capture_output=True,
        text=True,
    )

    # then:

    assert sub_proc.returncode != 0
    assert _ExecOperation.op_boot.value in sub_proc.stderr


def test_start_command_execution(tmp_path: Path):

    assert_test_func_name_embeds_str(_ExecOperation.op_start.value)

    # given:

    (
        proto_kernel_abs_path,
        ref_root_abs_path,
        project_dir_abs_path,
    ) = create_max_leaps_shape(tmp_path)

    # Bootstrap the env before running `start` - it assumes `venv` already exists:
    run_primer_main([str(proto_kernel_abs_path)])

    # when:

    sub_proc = subprocess.run(
        script_args(
            [
                str(proto_kernel_abs_path),
                _ExecOperation.op_start.value,
                start_app_example_main_func,
            ]
        ),
        capture_output=True,
        text=True,
        check=True,
    )

    # then:

    assert "Hello, world!" in sub_proc.stdout


def test_start_does_not_reinstall_dependencies(tmp_path: Path):

    assert_test_func_name_embeds_str(_ExecOperation.op_start.value)

    # given:

    ref_root_abs_path = switch_to_ref_root_abs_path(tmp_path)

    proto_kernel_dir_abs_path = ref_root_abs_path / _ConfConstInput.default_proto_conf_dir_rel_path
    proto_kernel_abs_path = create_plain_proto_kernel(proto_kernel_dir_abs_path)
    create_conf_primer_file(
        ref_root_abs_path,
        proto_kernel_dir_abs_path,
    )

    project_dir_abs_path = ref_root_abs_path / test_pyproject_src_dir_rel_path
    create_test_pyproject_toml(
        project_dir_abs_path,
        [
            # NOTE: Install `pip` to query package versions below (even if it might be a `venv` created with `uv`):
            _ConfConstGeneral.name_pip_package,
            "pyfakefs",
        ],
    )

    conf_env_dir_abs_path = ref_root_abs_path / _ConfConstClient.default_default_env_dir_rel_path
    create_conf_env_file(
        ref_root_abs_path,
        conf_env_dir_abs_path,
        project_dir_abs_path,
    )

    conf_client_dir_abs_path = ref_root_abs_path / _ConfConstPrimer.default_client_conf_dir_rel_path
    create_conf_client_file(
        ref_root_abs_path,
        conf_client_dir_abs_path,
        conf_env_dir_abs_path,
        project_dir_abs_path,
    )

    package_name = "pyfakefs"
    constraints_file = conf_env_dir_abs_path / _ConfConstEnv.default_version_constraints_file_basename
    constraints_file.write_text(f"{package_name}==5.7.4", encoding=_ConfConstGeneral.encoding_text)

    # Bootstrap the env before running `start` - it assumes `venv` already exists:
    run_primer_main([str(proto_kernel_abs_path)])

    venv_pip: str = str(ref_root_abs_path / _ConfConstEnv.default_dir_rel_path_venv / _ConfConstGeneral.file_rel_path_venv_bin / venv_pip_name())
    pip_freeze_output_install = get_command_output(f"{venv_pip} freeze")
    package_version_install = extract_package_version(pip_freeze_output_install, package_name)
    assert f"{package_name}==5.7.4" in pip_freeze_output_install

    # when:

    subprocess.run(
        script_args(
            [
                str(proto_kernel_abs_path),
                _ExecOperation.op_start.value,
                start_app_example_main_func,
            ]
        ),
        check=True,
    )

    # then:

    pip_freeze_output_after_start = get_command_output(f"{venv_pip} freeze")
    package_version_after_start = extract_package_version(
        pip_freeze_output_after_start,
        package_name,
    )
    assert package_version_install == package_version_after_start
