import os
from unittest.mock import patch

import pytest

from local_test.name_assertion import assert_test_module_name_embeds_str
from local_test.repo_tree import change_to_known_repo_path
from protoprimer.primer_kernel import (
    ConfField,
    _ConfLeap,
    _EnvState,
    VenvDriverType,
    _read_text_file,
    get_config,
)

_lconf_expected_target = "dst/default_env"


def test_relationship():
    assert_test_module_name_embeds_str(get_config.__name__)


@pytest.fixture
def proto_kernel_abs_path():
    with change_to_known_repo_path("."):
        if not os.path.isfile("./lconf") or os.path.islink("./lconf") or _read_text_file("./lconf").strip() != _lconf_expected_target:
            pytest.skip(f"`./lconf` does not point to {_lconf_expected_target}")
        abs_path = os.path.abspath("./src/proto_code/proto_kernel.py")
        # TODO: TODO_71_33_38_11.override_proto_kernel_abs_path_in_conf_getter.md:
        with patch("protoprimer.primer_kernel.get_proto_kernel_abs_path", return_value=abs_path):
            yield abs_path


def test_get_config_with_leap_primer(proto_kernel_abs_path):

    # given:

    # when:

    conf_data = get_config(_ConfLeap.leap_primer)

    # then:

    assert conf_data[ConfField.field_ref_root_dir_rel_path.value] == "../.."

    assert conf_data[ConfField.field_global_conf_dir_rel_path.value] == "gconf"


def test_get_config_with_leap_client(proto_kernel_abs_path):

    # given:

    # when:

    conf_data = get_config(_ConfLeap.leap_client)

    # then:

    assert conf_data[ConfField.field_local_conf_pointer_rel_path.value] == "lconf"

    assert conf_data[ConfField.field_default_env_dir_rel_path.value] == "dst/default_env"

    # FT_84_11_73_28.supported_python_versions.md:
    assert conf_data[ConfField.field_required_python_version.value] == "3.15.2"

    assert conf_data[ConfField.field_python_selector_file_rel_path.value] == "src/proto_code/python_selector_same.py"

    assert conf_data[ConfField.field_venv_driver.value] == "venv_uv"

    assert conf_data[ConfField.field_local_venv_dir_rel_path.value] == "venv"

    assert conf_data[ConfField.field_local_log_dir_rel_path.value] == "log"

    assert conf_data[ConfField.field_local_tmp_dir_rel_path.value] == "tmp"

    assert conf_data[ConfField.field_project_descriptors.value] == [
        {
            ConfField.field_build_root_dir_rel_path.value: "src/local_auth",
            ConfField.field_install_extras.value: [],
            ConfField.field_install_group.value: "install_auth",
        },
        {
            ConfField.field_build_root_dir_rel_path.value: "src/local_config_schema",
            ConfField.field_install_extras.value: [],
            ConfField.field_install_group.value: "install_main",
        },
        {
            ConfField.field_build_root_dir_rel_path.value: "src/local_contract_compatibility",
            ConfField.field_install_extras.value: [],
            ConfField.field_install_group.value: "install_main",
        },
        {
            ConfField.field_build_root_dir_rel_path.value: "src/local_doc",
            ConfField.field_install_extras.value: [],
            ConfField.field_install_group.value: "install_main",
        },
        {
            ConfField.field_build_root_dir_rel_path.value: "src/local_repo",
            ConfField.field_install_extras.value: [],
            ConfField.field_install_group.value: "install_main",
        },
        {
            ConfField.field_build_root_dir_rel_path.value: "src/local_test",
            ConfField.field_install_extras.value: [],
            ConfField.field_install_group.value: "install_main",
        },
        {
            ConfField.field_build_root_dir_rel_path.value: "src/metaprimer",
            ConfField.field_install_extras.value: [],
            ConfField.field_install_group.value: "install_main",
        },
        {
            ConfField.field_build_root_dir_rel_path.value: "src/protoprimer",
            ConfField.field_install_extras.value: ["test"],
            ConfField.field_install_group.value: "install_main",
        },
    ]

    assert conf_data[ConfField.field_install_specs.value] == [
        {
            "install_auth": {
                ConfField.field_extra_command_args.value: [],
            },
        },
        {
            "install_main": {
                ConfField.field_extra_command_args.value: [],
            },
        },
    ]


def test_get_config_with_leap_env(proto_kernel_abs_path):

    # given:

    # when:

    conf_data = get_config(_ConfLeap.leap_env)

    # then:

    assert conf_data[ConfField.field_python_selector_file_rel_path.value] == "src/proto_code/python_selector_py.py"


def test_get_config_with_leap_derived(proto_kernel_abs_path):

    # given:

    # when:

    conf_data = get_config(_ConfLeap.leap_derived)

    # then:

    assert conf_data.keys() == {
        _EnvState.state_proto_kernel_file_abs_path_inited.name,
        _EnvState.state_primer_conf_file_abs_path_inited.name,
        _EnvState.state_ref_root_dir_abs_path_inited.name,
        _EnvState.state_global_conf_dir_abs_path_inited.name,
        _EnvState.state_global_conf_file_abs_path_inited.name,
        _EnvState.state_selected_env_dir_rel_path_inited.name,
        _EnvState.state_local_conf_dir_abs_path_inited.name,
        _EnvState.state_local_conf_file_abs_path_inited.name,
        _EnvState.state_required_python_version_inited.name,
        _EnvState.state_selected_python_file_abs_path_inited.name,
        _EnvState.state_local_venv_dir_abs_path_inited.name,
        _EnvState.state_local_log_dir_abs_path_inited.name,
        _EnvState.state_local_run_dir_abs_path_inited.name,
        _EnvState.state_local_tmp_dir_abs_path_inited.name,
        _EnvState.state_local_cache_dir_abs_path_inited.name,
        _EnvState.state_venv_driver_inited.name,
        _EnvState.state_project_descriptors_inited.name,
        _EnvState.state_version_constraints_file_basename_inited.name,
    }

    # The default env is not a selection (`FT_03_31_63_70.environment_selection.md`):
    assert conf_data[_EnvState.state_selected_env_dir_rel_path_inited.name] is None

    # FT_84_11_73_28.supported_python_versions.md:
    assert conf_data[_EnvState.state_required_python_version_inited.name] == "3.15.2"

    assert conf_data[_EnvState.state_venv_driver_inited.name] == VenvDriverType.venv_uv.name

    assert conf_data[_EnvState.state_project_descriptors_inited.name] == [
        {
            ConfField.field_build_root_dir_rel_path.value: "src/local_auth",
            ConfField.field_install_extras.value: [],
            ConfField.field_install_group.value: "install_auth",
        },
        {
            ConfField.field_build_root_dir_rel_path.value: "src/local_config_schema",
            ConfField.field_install_extras.value: [],
            ConfField.field_install_group.value: "install_main",
        },
        {
            ConfField.field_build_root_dir_rel_path.value: "src/local_contract_compatibility",
            ConfField.field_install_extras.value: [],
            ConfField.field_install_group.value: "install_main",
        },
        {
            ConfField.field_build_root_dir_rel_path.value: "src/local_doc",
            ConfField.field_install_extras.value: [],
            ConfField.field_install_group.value: "install_main",
        },
        {
            ConfField.field_build_root_dir_rel_path.value: "src/local_repo",
            ConfField.field_install_extras.value: [],
            ConfField.field_install_group.value: "install_main",
        },
        {
            ConfField.field_build_root_dir_rel_path.value: "src/local_test",
            ConfField.field_install_extras.value: [],
            ConfField.field_install_group.value: "install_main",
        },
        {
            ConfField.field_build_root_dir_rel_path.value: "src/metaprimer",
            ConfField.field_install_extras.value: [],
            ConfField.field_install_group.value: "install_main",
        },
        {
            ConfField.field_build_root_dir_rel_path.value: "src/protoprimer",
            ConfField.field_install_extras.value: ["test"],
            ConfField.field_install_group.value: "install_main",
        },
    ]
