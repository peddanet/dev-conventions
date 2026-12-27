"""The documentation belongs to the code of the same commit (dev-conventions bundle v33).

Copied byte for byte to tests/test_docs_current.py; needs tools/ on sys.path
(tests/conftest.py) and a filled-in tools/docs_project.py. A change that
leaves the documentation behind fails the gate "tests" - locally, in the
pre-push hook, in release.sh and in CI - with one line per finding. Never
weaken this test or exempt a finding: update the documentation. The checks
themselves are tested in the dev-conventions repository.
"""
import docs_project
import pytest
from docs_state import DocsState


@pytest.mark.parametrize("check", DocsState.CHECKS)
def test_documentation_is_current(check: str) -> None:
    """Nothing in the documentation of this repository is outdated or missing.

    Args:
        check: Name of the check.
    """
    found = DocsState(docs_project).problems(check)
    if found:
        pytest.fail("\n" + "\n".join(found), pytrace=False)
