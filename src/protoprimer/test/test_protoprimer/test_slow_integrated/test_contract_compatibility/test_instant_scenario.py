"""
FT_21_75_54_18.instant_scenario.md
"""

import os
import subprocess
from pathlib import Path

from local_test.script_helper import script_args
from local_test.case_condition import requires_max_python
from local_test.fat_mocked_helper import (
    assert_editable_install,
    run_primer_main,
)
from local_test.integrated_helper import (
    create_min_leaps_shape,
    test_package_name,
)
from protoprimer.primer_kernel import (
    _ConfDst,
    _ExecOperation,
    _SyntaxArg,
    _TopDir,
)


# FT_84_11_73_28.supported_python_versions.md:
# NOTE: This test fails with `python` 3.7 because `pip` treats dependencies like
#       `"protoprimer @ file://{protoprimer_project_dir}"` as "Direct Reference" and
#       installs them in "regular" mode (copying files to site-packages) from `pypi.org`
#       rather than "editable" mode from the source.
#       This makes the installed code older than current sources.
#       If there were no changes, the test passes. It may fail otherwise.
#       This is not a problem with any other project except `protoprimer` itself
#       (because any other project does not use "editable" mode for `protoprimer`).
@requires_max_python
def test_instant_scenario(tmp_path: Path):
    """
    This test runs `proto_kernel` directly (rather than importing it via `entry_script`).

    It uses `create_min_leaps_shape` (see FT_59_95_81_63.tree_shape.md).
    """

    # given:

    (
        proto_kernel_abs_path,
        ref_root_abs_path,
        project_dir_abs_path,
    ) = create_min_leaps_shape(tmp_path)

    # when:

    run_primer_main(
        [
            str(proto_kernel_abs_path),
            _SyntaxArg.arg_v,
            _SyntaxArg.arg_v,
        ]
    )

    # then:

    assert_editable_install(project_dir_abs_path, test_package_name)

    gconf_dir = ref_root_abs_path / _ConfDst.dst_global.value
    lconf_dir = ref_root_abs_path / _ConfDst.dst_local.value

    assert not os.path.exists(gconf_dir)
    assert not os.path.exists(lconf_dir)

    assert os.path.exists(ref_root_abs_path / _TopDir.dir_log.value)
    assert os.path.exists(ref_root_abs_path / _TopDir.dir_venv.value)

    # when:
    # re-run in eval command - it should not fail:

    run_primer_main(
        [
            str(proto_kernel_abs_path),
            _ExecOperation.op_eval.value,
        ]
    )


@requires_max_python
def test_instant_scenario_start_presents_clean_argv(tmp_path: Path):
    """
    This test runs `_ExecOperation.op_start` directly via `proto_kernel`
    (rather than via a dedicated `entry_script`).

    Unlike a dedicated `entry_script` (whose own `sys.argv` is naturally clean),
    `op_start` runs in the same process/argv as `proto_kernel.py start <main_func>` itself,
    so it must strip its own `start`/`main_func` CLI args before calling the target function -
    otherwise a target function that inspects `sys.argv` on its own sees unexpected extra arguments.

    See also `test_instant_scenario_start_propagates_target_args_after_double_dash` below.

    FT_05_08_64_67.start_app.md.
    """

    # given:

    (
        proto_kernel_abs_path,
        ref_root_abs_path,
        project_dir_abs_path,
    ) = create_min_leaps_shape(tmp_path)

    run_primer_main([str(proto_kernel_abs_path)])

    # when:

    sub_proc = subprocess.run(
        script_args(
            [
                str(proto_kernel_abs_path),
                _ExecOperation.op_start.value,
                "local_doc.cmd_echo_app:custom_echo_app_main",
            ]
        ),
        capture_output=True,
        text=True,
        check=True,
    )

    # then:
    # no positional args leaked into the echoed `sys.argv`:

    assert sub_proc.stdout.strip() == "[]"


@requires_max_python
def test_instant_scenario_start_propagates_target_args_after_double_dash(tmp_path: Path):
    """
    FT_05_08_64_67.start_app.md:
    Tokens placed after a literal `--` are handed verbatim to the target function's own
    `sys.argv`, while tokens before it (even ones that look like target args) are still
    parsed as `proto_kernel`'s own CLI args.
    """

    # given:

    (
        proto_kernel_abs_path,
        ref_root_abs_path,
        project_dir_abs_path,
    ) = create_min_leaps_shape(tmp_path)

    run_primer_main([str(proto_kernel_abs_path)])

    # when:

    sub_proc = subprocess.run(
        script_args(
            [
                str(proto_kernel_abs_path),
                _ExecOperation.op_start.value,
                "local_doc.cmd_echo_app:custom_echo_app_main",
                _SyntaxArg.arg_double_dash,
                "foo",
                "bar",
            ]
        ),
        capture_output=True,
        text=True,
        check=True,
    )

    # then:
    # args after `--` reach the target verbatim:

    assert sub_proc.stdout.strip() == "['foo', 'bar']"


# FT_05_08_64_67.start_app.md
@requires_max_python
def test_instant_scenario_start_recurses_through_proto_main(tmp_path: Path):
    """
    FT_05_08_64_67.start_app.md:
    `protoprimer.primer_kernel:_proto_main` is an ordinary importable function, so it can be
    given to `op_start` as `main_func` like any other target. Since `_proto_main` itself
    re-parses whatever `sys.argv` it is handed (the same as running `proto_kernel.py` directly),
    chaining `start protoprimer.primer_kernel:_proto_main -- start <next> -- ...` recurses one
    more level per chain link, with each `--` unwrapping exactly one level - regardless of
    chain depth or how many args follow the final `--`.
    """

    # given:

    (
        proto_kernel_abs_path,
        ref_root_abs_path,
        project_dir_abs_path,
    ) = create_min_leaps_shape(tmp_path)

    run_primer_main([str(proto_kernel_abs_path)])

    _proto_main = "protoprimer.primer_kernel:_proto_main"
    echo_app = "local_doc.cmd_echo_app:custom_echo_app_main"

    # when/then:
    # one level of `_proto_main` recursion, one target arg:

    sub_proc_1 = subprocess.run(
        script_args(
            [
                str(proto_kernel_abs_path),
                _ExecOperation.op_start.value,
                _proto_main,
                _SyntaxArg.arg_double_dash,
                _ExecOperation.op_start.value,
                echo_app,
                _SyntaxArg.arg_double_dash,
                "qwer",
            ]
        ),
        capture_output=True,
        text=True,
        check=True,
    )
    assert sub_proc_1.stdout.strip() == "['qwer']"

    # when/then:
    # one level of `_proto_main` recursion, two target args:

    sub_proc_2 = subprocess.run(
        script_args(
            [
                str(proto_kernel_abs_path),
                _ExecOperation.op_start.value,
                _proto_main,
                _SyntaxArg.arg_double_dash,
                _ExecOperation.op_start.value,
                echo_app,
                _SyntaxArg.arg_double_dash,
                "qwer",
                "asdf",
            ]
        ),
        capture_output=True,
        text=True,
        check=True,
    )
    assert sub_proc_2.stdout.strip() == "['qwer', 'asdf']"

    # when/then:
    # two levels of `_proto_main` recursion, three target args:

    sub_proc_3 = subprocess.run(
        script_args(
            [
                str(proto_kernel_abs_path),
                _ExecOperation.op_start.value,
                _proto_main,
                _SyntaxArg.arg_double_dash,
                _ExecOperation.op_start.value,
                _proto_main,
                _SyntaxArg.arg_double_dash,
                _ExecOperation.op_start.value,
                echo_app,
                _SyntaxArg.arg_double_dash,
                "qwer",
                "asdf",
                "zxcv",
            ]
        ),
        capture_output=True,
        text=True,
        check=True,
    )
    assert sub_proc_3.stdout.strip() == "['qwer', 'asdf', 'zxcv']"
