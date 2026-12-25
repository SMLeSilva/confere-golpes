import json

from base import carregar_base
from config import PASTA_DADOS


def test_ids_sao_unicos():
    ids = [
        item["id"]
        for nome in ("golpes.json", "orientacoes.json")
        for item in json.loads((PASTA_DADOS / nome).read_text(encoding="utf-8"))
    ]
    assert len(carregar_base().itens) == len(ids) == len(set(ids))


def test_todo_item_tem_fonte_cadastrada():
    base = carregar_base()
    for item in base.itens.values():
        assert item.fontes
        assert set(item.fontes) <= set(base.fontes)


def test_toda_fonte_tem_link_seguro_e_uso():
    base = carregar_base()
    usadas = {fonte for item in base.itens.values() for fonte in item.fontes}
    assert usadas == set(base.fontes)
    assert all(fonte["url"].startswith("https://") for fonte in base.fontes.values())


def test_fontes_nao_se_repetem():
    base = carregar_base()
    ids = [f["id"] for f in base.fontes_dos_itens(["pix_med", "primeiros_passos"])]
    assert len(ids) == len(set(ids))
