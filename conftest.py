import builtins
import os

from local_test.encoding_guard import (
    compose_filter_warnings,
    ignored_message_patterns,
    ignored_module_names,
)
from local_test.tmp_dir_helper import get_tmp_dir_abs_path

# Do not collect `git worktree`-s of baseline commits (see `local_contract_compatibility`):
collect_ignore = [get_tmp_dir_abs_path(os.path.dirname(os.path.abspath(__file__)))]


def pytest_configure(config):

    if not hasattr(builtins, "EncodingWarning"):
        # Before `python` 3.10:
        return

    for filter_line in compose_filter_warnings(
        ignored_module_names,
        ignored_message_patterns,
    ):
        config.addinivalue_line("filterwarnings", filter_line)
