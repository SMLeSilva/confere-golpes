import json
from types import SimpleNamespace

import pytest
from google.genai import errors

from agente import (
    SEM_GARANTIA,
    SEM_RESPOSTA_SEGURA,
    Agente,
    AssistenteIndisponivel,
)


class ClienteFalso:
    def __init__(self, *retornos):
        self.retornos = list(retornos)
        self.chamadas = []
        self.models = self

    def generate_content(self, **dados):
        self.chamadas.append(dados)
        retorno = self.retornos.pop(0)
        if isinstance(retorno, Exception):
            raise retorno
        return SimpleNamespace(text=retorno)


def analise(**campos):
    padrao = {
        "nivel": "golpe_provavel",
        "resposta": "Isso parece golpe.",
        "sinais": [],
        "passos": [],
        "itens_usados": ["falsa_central"],
    }
    return json.dumps({**padrao, **campos})


def erro(codigo):
    return errors.APIError(codigo, {"error": {"message": "falha", "status": "X"}})


def responder(retorno, pergunta="Ligaram do banco", **opcoes):
    return Agente(cliente=ClienteFalso(retorno)).responder(pergunta, **opcoes)


def test_resposta_traz_fontes_da_base():
    resposta = responder(analise())
    assert resposta.nivel == "golpe_provavel"
    assert {f["id"] for f in resposta.fontes} == {
        "glossario_mj",
        "enccla_falsa_central",
        "golpes_recorrentes",
    }


def test_sem_item_da_base_vira_falta_de_informacao():
    resposta = responder(analise(itens_usados=["golpe_inventado"]))
    assert resposta.nivel == "falta_informacao"
    assert resposta.texto == SEM_RESPOSTA_SEGURA


def test_corta_prazo_telefone_e_site_inventados():
    resposta = responder(
        analise(
            resposta="Conteste em até 80 dias. O dinheiro volta em 48 horas.",
            passos=[
                "Ligue para 0800 999 8888",
                "Acesse www.recupere-pix.com.br",
                "Reclame no telefone 145",
            ],
            itens_usados=["pix_med"],
        )
    )
    assert resposta.texto == "Conteste em até 80 dias."
    assert resposta.passos == ["Reclame no telefone 145"]
    assert resposta.cortes == 3


def test_nao_manda_usar_contato_do_golpista():
    resposta = responder(
        analise(
            resposta="O link banco-seguro.com não é oficial.",
            passos=[
                "Ligue para 0800 123 4567",
                "Acesse banco-seguro.com",
                "Conteste o Pix de R$ 2.500,00",
            ],
        ),
        "Pediram R$ 2.500, mandaram banco-seguro.com e o telefone 0800 123 4567",
    )
    assert resposta.texto == "O link banco-seguro.com não é oficial."
    assert resposta.passos == ["Conteste o Pix de R$ 2.500,00"]


@pytest.mark.parametrize(
    "texto, esperado",
    [
        ("Isso não parece ser um golpe, mas uma compra legítima.", SEM_GARANTIA),
        ("Não achei sinais conhecidos.", "Não achei sinais conhecidos."),
    ],
)
def test_nao_promete_que_e_seguro(texto, esperado):
    resposta = responder(
        analise(nivel="sem_sinais", resposta=texto, itens_usados=["sinais_gerais"])
    )
    assert resposta.texto == esperado


def test_dado_pessoal_nao_chega_na_ia():
    cliente = ClienteFalso(analise())
    Agente(cliente=cliente).responder(
        "Passei meu CPF 123.456.789-09", [("user", "minha senha é 4839")]
    )
    enviado = str(cliente.chamadas[0]["contents"])
    assert "123.456.789-09" not in enviado
    assert "4839" not in enviado


def test_tenta_o_segundo_modelo_quando_o_limite_acaba():
    cliente = ClienteFalso(erro(429), analise())
    resposta = Agente(cliente=cliente, modelos=("a", "b")).responder("Oi")
    assert resposta.modelo == "b"


@pytest.mark.parametrize("falhas", [(erro(429), erro(503)), ("", "isto não é json")])
def test_avisa_quando_nenhum_modelo_responde(falhas):
    with pytest.raises(AssistenteIndisponivel):
        Agente(cliente=ClienteFalso(*falhas), modelos=("a", "b")).responder("Oi")


def test_conversa_comeca_pela_pessoa():
    cliente = ClienteFalso(analise())
    historico = [("user", "a"), ("model", "b")] * 4 + [("model", "c")]
    Agente(cliente=cliente).responder("Oi", historico)
    assert cliente.chamadas[0]["contents"][0].role == "user"


def test_base_inteira_vai_nas_instrucoes():
    agente = Agente(cliente=ClienteFalso())
    assert "{base}" not in agente.instrucoes
    assert all(f"[{item}]" in agente.instrucoes for item in agente.base.itens)
