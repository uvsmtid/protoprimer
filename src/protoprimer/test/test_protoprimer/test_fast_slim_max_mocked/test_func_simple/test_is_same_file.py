import os

from local_test.case_condition import requires_posix
from local_test.name_assertion import assert_test_module_name_embeds_str
from protoprimer.primer_kernel import _is_same_file


def test_relationship():
    assert_test_module_name_embeds_str(
        _is_same_file.__name__,
    )


def test_same_path_is_same_file(tmp_path):
    file_path = tmp_path / "python"
    file_path.write_text("", encoding="utf-8")

    assert _is_same_file(str(file_path), str(file_path))


def test_hard_link_is_same_file(tmp_path):
    file_path = tmp_path / "python"
    file_path.write_text("", encoding="utf-8")
    link_path = tmp_path / "python3"
    os.link(str(file_path), str(link_path))

    assert _is_same_file(str(file_path), str(link_path))


@requires_posix
def test_symlink_is_same_file(tmp_path):
    file_path = tmp_path / "python3.15"
    file_path.write_text("", encoding="utf-8")
    link_path = tmp_path / "python"
    os.symlink(str(file_path), str(link_path))

    assert _is_same_file(str(file_path), str(link_path))


def test_file_with_the_same_content_is_not_same_file(tmp_path):
    one_path = tmp_path / "python"
    other_path = tmp_path / "other"
    one_path.write_text("", encoding="utf-8")
    other_path.write_text("", encoding="utf-8")

    assert not _is_same_file(str(one_path), str(other_path))
