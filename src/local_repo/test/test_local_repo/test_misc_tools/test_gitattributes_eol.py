import pathlib
import subprocess


def test_tracked_text_files_are_lf():
    """
    `.gitattributes` makes every tracked text file LF in the index and in the working tree on every platform.
    """

    # given:

    repo_dir_path = pathlib.Path(__file__).resolve().parent

    # when:

    eol_lines = subprocess.run(
        ["git", "ls-files", "--eol"],
        cwd=str(repo_dir_path),
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()

    # then:

    assert eol_lines
    violations = []
    for eol_line in eol_lines:
        eol_info, _, file_path = eol_line.partition("\t")
        index_eol, work_eol, attr_info = eol_info.split(None, 2)
        if index_eol == "i/lf" and "eol=lf" not in attr_info:
            violations.append(f"no `eol=lf` attribute: {file_path}")
        if "crlf" in index_eol or "mixed" in index_eol or "crlf" in work_eol or "mixed" in work_eol:
            violations.append(f"not LF [{index_eol} {work_eol}]: {file_path}")
    assert violations == []
