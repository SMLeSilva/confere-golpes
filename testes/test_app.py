from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import agente
from agente import AssistenteIndisponivel, Resposta

APP = str(Path(__file__).resolve().parent.parent / "src" / "app.py")


@pytest.fixture
def app(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "chave-de-teste")
    return AppTest.from_file(APP, default_timeout=20)


def test_abre_com_aviso_e_exemplos(app):
    app.run()
    assert not app.exception
    assert "Não envie senha" in app.caption[0].value
    assert len(app.button) == 3


def test_exemplo_gera_resposta_com_nivel_e_fonte(app, monkeypatch):
    resposta = Resposta(
        "golpe_provavel",
        "Não pague R$ 10 nem R$ 20.",
        passos=["Desligue"],
        fontes=[{"titulo": "Guia", "url": "https://exemplo.org", "orgao": "Órgão"}],
    )
    monkeypatch.setattr(agente.Agente, "responder", lambda *_: resposta)
    app.run()
    app.button[0].click().run()
    assert not app.exception
    assert "Parece golpe" in app.error[0].value
    assert len(app.chat_message) == 2
    app.run()
    assert len(app.chat_message) == 2


def test_falha_da_ia_mostra_orientacao(app, monkeypatch):
    def falhar(*_):
        raise AssistenteIndisponivel("limite")

    monkeypatch.setattr(agente.Agente, "responder", falhar)
    app.run()
    app.chat_input[0].set_value("Oi").run()
    assert not app.exception
    assert "não pague" in app.warning[0].value


def test_sem_chave_explica_o_que_falta(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    app = AppTest.from_file(APP, default_timeout=20).run()
    assert "GEMINI_API_KEY" in app.info[0].value
