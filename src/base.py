import json
from dataclasses import dataclass
from functools import lru_cache

from config import PASTA_DADOS


@dataclass(frozen=True)
class Item:
    id: str
    nome: str
    texto: str
    fontes: tuple


@dataclass(frozen=True)
class Base:
    itens: dict
    fontes: dict

    def texto(self):
        return "\n\n".join(item.texto for item in self.itens.values())

    def fontes_dos_itens(self, ids):
        vistas = []
        for item_id in ids:
            for fonte_id in self.itens[item_id].fontes:
                if fonte_id not in vistas:
                    vistas.append(fonte_id)
        return [self.fontes[fonte_id] for fonte_id in vistas]


def _ler(nome):
    return json.loads((PASTA_DADOS / nome).read_text(encoding="utf-8"))


def _lista(titulo, linhas):
    return titulo + "\n" + "\n".join(f"- {linha}" for linha in linhas)


def _item_golpe(golpe):
    texto = "\n".join(
        [
            f"[{golpe['id']}] {golpe['nome']}",
            golpe["como_funciona"],
            _lista("Sinais:", golpe["sinais"]),
            _lista("O que fazer:", golpe["o_que_fazer"]),
        ]
    )
    return Item(golpe["id"], golpe["nome"], texto, tuple(golpe["fontes"]))


def _item_orientacao(orientacao):
    texto = _lista(
        f"[{orientacao['id']}] {orientacao['titulo']}", orientacao["conteudo"]
    )
    return Item(
        orientacao["id"], orientacao["titulo"], texto, tuple(orientacao["fontes"])
    )


@lru_cache(maxsize=1)
def carregar_base():
    itens = [_item_golpe(golpe) for golpe in _ler("golpes.json")]
    itens += [_item_orientacao(o) for o in _ler("orientacoes.json")]
    fontes = {fonte["id"]: fonte for fonte in _ler("fontes.json")}
    return Base({item.id: item for item in itens}, fontes)
