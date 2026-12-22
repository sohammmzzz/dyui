"""First-run hints: `dyui new` says which installs a template needs; missing SDKs are named in the chat."""
import argparse

from dyui.app import _public_error
from dyui.cli import cmd_new
from dyui.llm._errors import missing_sdk


def test_new_openai_template_prints_install_step(tmp_path, capsys):
    assert cmd_new(argparse.Namespace(template="openai", dir=str(tmp_path / "bot"))) == 0
    out = capsys.readouterr().out
    assert "pip install -r requirements.txt" in out and "cp .env.example .env" in out
    assert out.index("pip install") < out.index("dyui run")


def test_new_basic_template_needs_no_install(tmp_path, capsys):
    assert cmd_new(argparse.Namespace(template="basic", dir=str(tmp_path / "bot"))) == 0
    out = capsys.readouterr().out
    assert "pip install" not in out and "dyui run" in out


def test_missing_sdk_error_names_the_extra_in_the_chat():
    assert 'pip install "dyui[openai]"' in _public_error(missing_sdk("openai"))


def test_other_errors_stay_generic():
    assert _public_error(RuntimeError("/home/me/secret path")) == "RuntimeError: something went wrong while replying."
