"""Every hosted model endpoint must require a Modal proxy token (ERP-136).

The deploy scripts are read, not imported: `modal` is a deploy tool, not a project dependency.
"""

import ast
from pathlib import Path

import pytest

DEPLOY_DIR = Path(__file__).resolve().parents[2] / "deploy"
WEB_DECORATORS = {"web_server", "asgi_app", "wsgi_app", "fastapi_endpoint"}


def _web_decorators(path: Path) -> list[ast.expr]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return [
        decorator
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef)
        for decorator in node.decorator_list
        if isinstance(decorator, ast.Call)
        and isinstance(decorator.func, ast.Attribute)
        and decorator.func.attr in WEB_DECORATORS
    ]


@pytest.mark.parametrize("script", ["modal_ollama.py", "modal_ollama_ci.py"])
def test_web_endpoint_requires_proxy_auth(script: str) -> None:
    decorators = _web_decorators(DEPLOY_DIR / script)

    assert decorators, f"no web endpoint found in {script}"
    for decorator in decorators:
        keywords = {k.arg: k.value for k in decorator.keywords}
        value = keywords.get("requires_proxy_auth")
        assert isinstance(value, ast.Constant) and value.value is True
