from __future__ import annotations

import os
from local_test.integrated_helper import test_python_version
from local_test.name_assertion import assert_test_module_name_embeds_str
from metaprimer.conf_renderer import (
    RenderConfigVisitor,
    RootNode_client,
)
from protoprimer.primer_kernel import (
    _ConfConstEnv,
    ConfField,
    _TermColor,
)


def test_relationship():
    assert_test_module_name_embeds_str(RootNode_client.__name__)


def test_render_client_config_data_with_unused_fields():

    state_global_conf_file_abs_path_inited = "/abs/path/to/file.json"

    config_data = {
        ConfField.field_local_conf_pointer_rel_path.value: "lconf",
        ConfField.field_default_env_dir_rel_path.value: "dst/default_env",
        ConfField.field_env_selector_file_rel_path.value: "path/to/test_env_selector.py",
        ConfField.field_required_python_version.value: test_python_version,
        ConfField.field_python_selector_file_rel_path.value: "path/to/test_python_selector.py",
        ConfField.field_local_venv_dir_rel_path.value: "venv",
        ConfField.field_local_log_dir_rel_path.value: "log",
        ConfField.field_local_tmp_dir_rel_path.value: "tmp",
        "whatever_test": 5,
    }

    root_node = RootNode_client(
        node_indent=0,
        orig_data=config_data,
        state_global_conf_file_abs_path_inited=state_global_conf_file_abs_path_inited,
    )

    expected_output = f"""
{_TermColor.config_comment.value}# The `leap_client` data is loaded from the [/abs/path/to/file.json] file.{_TermColor.reset_style.value}
leap_client = (
    \n\
    {{
        \n\
        {_TermColor.config_comment.value}# Field `local_conf_pointer_rel_path` points to local config dir (as opposed to the global config dir `global_conf_dir_rel_path`).{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# The path is relative to the `ref_root` dir specified in the `ref_root_dir_rel_path` field.{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# The basename of this path is a file with the path (relative to `ref_root`) to the actual dir with environment-specific config.{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# If the file does not exist yet, its content is set from:{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# *   either field `default_env_dir_rel_path`,{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# *   or arg `--env` which can also be used to re-set the file content to a new path.{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# See `state_global_conf_dir_abs_path_inited` in `leap_derived` -{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# normally, the resolved local config dir contains all local environment-specific config files.{_TermColor.reset_style.value}
        "local_conf_pointer_rel_path": "lconf",
        \n\
        {_TermColor.config_comment.value}# Field `default_env_dir_rel_path` is the default path which the `local_conf_pointer_rel_path` file can point to.{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# The path is relative to the `ref_root` dir specified in the `ref_root_dir_rel_path` field.{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# The path is ignored when the `local_conf_pointer_rel_path` file already exists.{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# Arg `--env` overrides this `default_env_dir_rel_path` field.{_TermColor.reset_style.value}
        "default_env_dir_rel_path": "dst/default_env",
        \n\
        {_TermColor.config_comment.value}# Field `env_selector_file_rel_path` specifies rel path to the env selector (see `FT_03_31_63_70.environment_selection.md`).{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# The path is relative to the `ref_root` dir specified in the `ref_root_dir_rel_path` field.{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# Arg `--env` overrides the env selected by it.{_TermColor.reset_style.value}
        "env_selector_file_rel_path": "path/to/test_env_selector.py",
        \n\
        {_TermColor.config_comment.value}# Field `required_python_version` selects `python` version.{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# The value specifies the version of `python` interpreter which is used to create `venv` (e.g. "{_ConfConstEnv.latest_known_python_version}").{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# This field can be specified in global config (see `leap_client`) but it is override-able by local environment-specific config (see `leap_env`).{_TermColor.reset_style.value}
        "required_python_version": "{test_python_version}",
        \n\
        {_TermColor.config_comment.value}# Field `python_selector_file_rel_path` specifies rel path to `python` selector.{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# The selector is a standalone script written in `python` which must implement `select_python_file_abs_path` function.{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# This field can be specified in global config (see `leap_client`) but it is override-able by local environment-specific config (see `leap_env`).{_TermColor.reset_style.value}
        "python_selector_file_rel_path": "path/to/test_python_selector.py",
        \n\
        {_TermColor.config_comment.value}# Field `local_venv_dir_rel_path` points to the dir where `venv` (`python` virtual environment) is created.{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# The path is relative to the `ref_root` dir specified in the `ref_root_dir_rel_path` field.{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# This field can be specified in global config (see `leap_client`) but it is override-able by local environment-specific config (see `leap_env`).{_TermColor.reset_style.value}
        "local_venv_dir_rel_path": "venv",
        \n\
        {_TermColor.config_comment.value}# Field `local_log_dir_rel_path` points to the dir with log files created for each script execution.{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# The path is relative to the `ref_root` dir specified in the `ref_root_dir_rel_path` field.{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# This field can be specified in global config (see `leap_client`) but it is override-able by local environment-specific config (see `leap_env`).{_TermColor.reset_style.value}
        "local_log_dir_rel_path": "log",
        \n\
        {_TermColor.config_comment.value}# Field `local_tmp_dir_rel_path` points to the dir with temporary files created for some commands.{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# The path is relative to the `ref_root` dir specified in the `ref_root_dir_rel_path` field.{_TermColor.reset_style.value}
        {_TermColor.config_comment.value}# This field can be specified in global config (see `leap_client`) but it is override-able by local environment-specific config (see `leap_env`).{_TermColor.reset_style.value}
        "local_tmp_dir_rel_path": "tmp",
        \n\
        {_TermColor.config_missing.value}# Field `local_cache_dir_rel_path` points to the dir with cached files created for some commands.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# The path is relative to the `ref_root` dir specified in the `ref_root_dir_rel_path` field.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# This field can be specified in global config (see `leap_client`) but it is override-able by local environment-specific config (see `leap_env`).{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# "local_cache_dir_rel_path": None,{_TermColor.reset_style.value}
        \n\
        {_TermColor.config_missing.value}# Field `venv_driver` selects a tool to manage packages:{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# *   specify "venv_pip" to use native `pip`,{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# *   specify "venv_uv" to use fast `uv`.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# This field can be specified in global config (see `leap_client`) but it is override-able by local environment-specific config (see `leap_env`).{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# "venv_driver": None,{_TermColor.reset_style.value}
        \n\
        {_TermColor.config_missing.value}# Field `project_descriptors` lists `python` projects and their installation details.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# This field can be specified in global config (see `leap_client`) but it is override-able by local environment-specific config (see `leap_env`).{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# Note that the `protoprimer` does not manage package dependencies itself.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# Instead, the `protoprimer` relies on `pyproject.toml` file per `python` project to specify these dependencies.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# See `state_project_descriptors_inited` in `leap_derived`.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# "project_descriptors": [{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# ],{_TermColor.reset_style.value}
        \n\
        {_TermColor.config_unused.value}# This value is not used by the `protoprimer`.{_TermColor.reset_style.value}
        "whatever_test": 5,
    }}
)\
"""
    assert RenderConfigVisitor().render_node(root_node) == expected_output


def test_render_empty_client_config_data():
    state_global_conf_file_abs_path_inited = "/abs/path/to/empty_file.json"

    config_data = {}

    root_node = RootNode_client(
        node_indent=0,
        orig_data=config_data,
        state_global_conf_file_abs_path_inited=state_global_conf_file_abs_path_inited,
    )

    expected_output = f"""
{_TermColor.config_comment.value}# The `leap_client` data is loaded from the [/abs/path/to/empty_file.json] file.{_TermColor.reset_style.value}
leap_client = (
    \n\
    {{
        \n\
        {_TermColor.config_missing.value}# Field `local_conf_pointer_rel_path` points to local config dir (as opposed to the global config dir `global_conf_dir_rel_path`).{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# The path is relative to the `ref_root` dir specified in the `ref_root_dir_rel_path` field.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# The basename of this path is a file with the path (relative to `ref_root`) to the actual dir with environment-specific config.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# If the file does not exist yet, its content is set from:{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# *   either field `default_env_dir_rel_path`,{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# *   or arg `--env` which can also be used to re-set the file content to a new path.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# See `state_global_conf_dir_abs_path_inited` in `leap_derived` -{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# normally, the resolved local config dir contains all local environment-specific config files.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# "local_conf_pointer_rel_path": None,{_TermColor.reset_style.value}
        \n\
        {_TermColor.config_missing.value}# Field `default_env_dir_rel_path` is the default path which the `local_conf_pointer_rel_path` file can point to.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# The path is relative to the `ref_root` dir specified in the `ref_root_dir_rel_path` field.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# The path is ignored when the `local_conf_pointer_rel_path` file already exists.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# Arg `--env` overrides this `default_env_dir_rel_path` field.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# "default_env_dir_rel_path": None,{_TermColor.reset_style.value}
        \n\
        {_TermColor.config_missing.value}# Field `env_selector_file_rel_path` specifies rel path to the env selector (see `FT_03_31_63_70.environment_selection.md`).{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# The path is relative to the `ref_root` dir specified in the `ref_root_dir_rel_path` field.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# Arg `--env` overrides the env selected by it.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# "env_selector_file_rel_path": None,{_TermColor.reset_style.value}
        \n\
        {_TermColor.config_missing.value}# Field `required_python_version` selects `python` version.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# The value specifies the version of `python` interpreter which is used to create `venv` (e.g. "{_ConfConstEnv.latest_known_python_version}").{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# This field can be specified in global config (see `leap_client`) but it is override-able by local environment-specific config (see `leap_env`).{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# "required_python_version": None,{_TermColor.reset_style.value}
        \n\
        {_TermColor.config_missing.value}# Field `python_selector_file_rel_path` specifies rel path to `python` selector.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# The selector is a standalone script written in `python` which must implement `select_python_file_abs_path` function.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# This field can be specified in global config (see `leap_client`) but it is override-able by local environment-specific config (see `leap_env`).{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# "python_selector_file_rel_path": None,{_TermColor.reset_style.value}
        \n\
        {_TermColor.config_missing.value}# Field `local_venv_dir_rel_path` points to the dir where `venv` (`python` virtual environment) is created.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# The path is relative to the `ref_root` dir specified in the `ref_root_dir_rel_path` field.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# This field can be specified in global config (see `leap_client`) but it is override-able by local environment-specific config (see `leap_env`).{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# "local_venv_dir_rel_path": None,{_TermColor.reset_style.value}
        \n\
        {_TermColor.config_missing.value}# Field `local_log_dir_rel_path` points to the dir with log files created for each script execution.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# The path is relative to the `ref_root` dir specified in the `ref_root_dir_rel_path` field.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# This field can be specified in global config (see `leap_client`) but it is override-able by local environment-specific config (see `leap_env`).{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# "local_log_dir_rel_path": None,{_TermColor.reset_style.value}
        \n\
        {_TermColor.config_missing.value}# Field `local_tmp_dir_rel_path` points to the dir with temporary files created for some commands.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# The path is relative to the `ref_root` dir specified in the `ref_root_dir_rel_path` field.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# This field can be specified in global config (see `leap_client`) but it is override-able by local environment-specific config (see `leap_env`).{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# "local_tmp_dir_rel_path": None,{_TermColor.reset_style.value}
        \n\
        {_TermColor.config_missing.value}# Field `local_cache_dir_rel_path` points to the dir with cached files created for some commands.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# The path is relative to the `ref_root` dir specified in the `ref_root_dir_rel_path` field.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# This field can be specified in global config (see `leap_client`) but it is override-able by local environment-specific config (see `leap_env`).{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# "local_cache_dir_rel_path": None,{_TermColor.reset_style.value}
        \n\
        {_TermColor.config_missing.value}# Field `venv_driver` selects a tool to manage packages:{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# *   specify "venv_pip" to use native `pip`,{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# *   specify "venv_uv" to use fast `uv`.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# This field can be specified in global config (see `leap_client`) but it is override-able by local environment-specific config (see `leap_env`).{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# "venv_driver": None,{_TermColor.reset_style.value}
        \n\
        {_TermColor.config_missing.value}# Field `project_descriptors` lists `python` projects and their installation details.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# This field can be specified in global config (see `leap_client`) but it is override-able by local environment-specific config (see `leap_env`).{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# Note that the `protoprimer` does not manage package dependencies itself.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# Instead, the `protoprimer` relies on `pyproject.toml` file per `python` project to specify these dependencies.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# See `state_project_descriptors_inited` in `leap_derived`.{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# "project_descriptors": [{_TermColor.reset_style.value}
        {_TermColor.config_missing.value}# ],{_TermColor.reset_style.value}
    }}
)\
"""
    assert RenderConfigVisitor().render_node(root_node) == expected_output


def test_render_client_config_data_with_unused_fields_quiet():
    state_global_conf_file_abs_path_inited = "/abs/path/to/file.json"

    config_data = {
        ConfField.field_local_conf_pointer_rel_path.value: "lconf",
        ConfField.field_default_env_dir_rel_path.value: "dst/default_env",
        ConfField.field_required_python_version.value: test_python_version,
        ConfField.field_python_selector_file_rel_path.value: "path/to/test_python_selector.py",
        ConfField.field_local_venv_dir_rel_path.value: "venv",
        ConfField.field_local_log_dir_rel_path.value: "log",
        ConfField.field_local_tmp_dir_rel_path.value: "tmp",
        "whatever_test": 5,
    }

    root_node = RootNode_client(
        node_indent=0,
        orig_data=config_data,
        state_global_conf_file_abs_path_inited=state_global_conf_file_abs_path_inited,
    )

    expected_output = f"""\
leap_client = (
    {{
        "local_conf_pointer_rel_path": "lconf",
        "default_env_dir_rel_path": "dst/default_env",
        "required_python_version": "{test_python_version}",
        "python_selector_file_rel_path": "path/to/test_python_selector.py",
        "local_venv_dir_rel_path": "venv",
        "local_log_dir_rel_path": "log",
        "local_tmp_dir_rel_path": "tmp",
        "whatever_test": 5,
    }}
)\
"""
    assert RenderConfigVisitor(is_quiet=True).render_node(root_node) == expected_output


def test_render_ignores_platform_line_separator(monkeypatch):
    """
    The rendered config is the same on every platform: never `os.linesep`.
    """

    # given:

    config_data = {
        ConfField.field_local_conf_pointer_rel_path.value: "lconf",
    }
    root_node = RootNode_client(
        node_indent=0,
        orig_data=config_data,
        state_global_conf_file_abs_path_inited="/abs/path/to/file.json",
    )
    expected_output = RenderConfigVisitor().render_node(root_node)

    # when:

    monkeypatch.setattr(os, "linesep", "\r\n")
    actual_output = RenderConfigVisitor().render_node(root_node)

    # then:

    assert actual_output == expected_output
    assert "\r" not in actual_output
