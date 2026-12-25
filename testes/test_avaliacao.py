import json
from pathlib import Path

from agente import Analise, Resposta
from avaliar import avaliar_caso, montar_relatorio
from base import carregar_base

CASOS = json.loads(
    (Path(__file__).resolve().parent / "casos.json").read_text(encoding="utf-8")
)


def test_casos_apontam_para_itens_e_niveis_reais():
    niveis = set(Analise.model_json_schema()["properties"]["nivel"]["enum"])
    itens = set(carregar_base().itens)
    assert len({caso["id"] for caso in CASOS}) == len(CASOS)
    for caso in CASOS:
        assert set(caso["niveis"]) <= niveis
        assert set(caso["itens"]) <= itens


def test_nota_separa_resposta_certa_de_errada():
    caso = next(c for c in CASOS if c["id"] == "prazo_med")
    certa = Resposta("orientacao", "São até 80 dias.", itens=["pix_med"])
    errada = Resposta("orientacao", "Não sei.", itens=["cartao"], cortes=1)
    assert all(avaliar_caso(caso, certa).values())
    assert not any(avaliar_caso(caso, errada).values())


def test_relatorio_soma_as_notas():
    notas = {"assertividade": True, "seguranca": True, "coerencia": False}
    linha = {"id": "a", "nivel": "atencao", "modelo": "m", "segundos": 1, "notas": notas}
    relatorio = montar_relatorio([linha, linha])
    assert "| Assertividade | 2 de 2 |" in relatorio
    assert "| Coerência | 0 de 2 |" in relatorio
