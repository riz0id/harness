import pytest

from shell_lang.expand import expand
from shell_lang.render import render

SCRIPTS: list[str] = [
    "#!/bin/bash\n"
    "f() {\n"
    "  for x in *.txt; do\n"
    '    if [ -f "$x" ]; then\n'
    '      echo "$x"\n'
    "    fi\n"
    "  done\n"
    "}\n"
    "f\n",
    "cat <<'EOF' > out.txt\n"
    "$HOME\n"
    "EOF\n"
    "ls\n",
    "case $1 in\n"
    "  a) echo one ;;\n"
    "  *) echo other ;;\n"
    "esac\n",
    "ls 2>/dev/null && echo ok || echo no\n",
]


@pytest.mark.parametrize("source", SCRIPTS)
def test_script_expands_and_renders_stably(source: str) -> None:
    once: str = render(expand(source))
    twice: str = render(expand(once))
    assert twice == once
