import pytest

from shell_lang.heredoc import HereBody, Stripped, original_position, scan

CASES: list[tuple[str, str, list[HereBody]]] = [
    ("ls\n", "ls\n", []),
    ("cat <<EOF\nhi\nEOF\n", "cat <<EOF\n", [HereBody("EOF", False, "hi\n")]),
    ("cat <<'EOF'\n$x\nEOF\n", "cat <<'EOF'\n", [HereBody("EOF", True, "$x\n")]),
    ("cat <<-EOF\n\thi\n\tEOF\n", "cat <<-EOF\n", [HereBody("EOF", False, "hi\n")]),
    (
        "cat <<A <<B\na\nA\nb\nB\n",
        "cat <<A <<B\n",
        [HereBody("A", False, "a\n"), HereBody("B", False, "b\n")],
    ),
    ("echo '<<EOF'\n", "echo '<<EOF'\n", []),
    ("cat <<< word\n", "cat <<< word\n", []),
    ("cat <<EOF", "cat <<EOF", [HereBody("EOF", False, "")]),
]


@pytest.mark.parametrize(("source", "text", "bodies"), CASES)
def test_scan_strips_here_document_bodies(
    source: str, text: str, bodies: list[HereBody]
) -> None:
    result: Stripped = scan(source)
    assert result.text == text
    assert result.bodies == bodies


def test_original_position_maps_past_removed_body() -> None:
    result: Stripped = scan("cat <<EOF\nhi\nEOF\nls\n")
    assert original_position(result, 0) == 0
    assert original_position(result, 10) == 17
