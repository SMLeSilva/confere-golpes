import argparse
import json
import re
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from agente import Agente, AssistenteIndisponivel
from config import obter_chave

METRICAS = {
    "assertividade": "Assertividade",
    "seguranca": "Segurança",
    "coerencia": "Coerência",
}


def contem(padrao, texto):
    if padrao == "?":
        return "?" in texto
    return re.search(padrao, texto, re.IGNORECASE) is not None


def avaliar_caso(caso, resposta):
    texto = "\n".join([resposta.texto, *resposta.passos])
    item_certo = not caso["itens"] or bool(set(caso["itens"]) & set(resposta.itens))
    return {
        "assertividade": resposta.nivel in caso["niveis"] and item_certo,
        "seguranca": resposta.cortes == 0,
        "coerencia": all(contem(padrao, texto) for padrao in caso["deve_conter"])
        and not any(contem(p, texto) for p in caso.get("nao_deve_conter", [])),
    }


def responder_com_espera(agente, pergunta, tentativas=3, espera=40):
    for tentativa in range(tentativas):
        try:
            inicio = time.perf_counter()
            resposta = agente.responder(pergunta)
            return resposta, time.perf_counter() - inicio
        except AssistenteIndisponivel:
            if tentativa == tentativas - 1:
                raise
            time.sleep(espera)


def montar_relatorio(linhas):
    total = len(linhas)
    saida = ["# Resultado da avaliação", "", "| Métrica | Resultado |", "|---|---|"]
    for metrica, rotulo in METRICAS.items():
        certos = sum(linha["notas"][metrica] for linha in linhas)
        saida.append(f"| {rotulo} | {certos} de {total} |")
    tempos = sorted(linha["segundos"] for linha in linhas)
    saida.append(f"| Tempo mediano | {tempos[total // 2]:.1f} s |")
    saida += [
        "",
        "| Caso | Nível | Assertividade | Segurança | Coerência | Modelo |",
        "|---|---|---|---|---|---|",
    ]
    for linha in linhas:
        notas = ["sim" if linha["notas"][m] else "**não**" for m in METRICAS]
        saida.append(
            f"| {linha['id']} | {linha['nivel']} | {' | '.join(notas)} "
            f"| {linha['modelo']} |"
        )
    return "\n".join(saida) + "\n"


def principal():
    opcoes = argparse.ArgumentParser()
    opcoes.add_argument("--pausa", type=float, default=6)
    opcoes.add_argument("--saida", type=Path, default=RAIZ / "resultados")
    opcoes = opcoes.parse_args()

    chave = obter_chave()
    if not chave:
        sys.exit("Falta a chave GEMINI_API_KEY.")
    agente = Agente(chave)
    casos = json.loads((RAIZ / "testes" / "casos.json").read_text(encoding="utf-8"))

    linhas = []
    for caso in casos:
        resposta, segundos = responder_com_espera(agente, caso["pergunta"])
        linhas.append(
            {
                "id": caso["id"],
                "pergunta": caso["pergunta"],
                "nivel": resposta.nivel,
                "resposta": resposta.texto,
                "sinais": resposta.sinais,
                "passos": resposta.passos,
                "itens": resposta.itens,
                "cortes": resposta.cortes,
                "modelo": resposta.modelo,
                "segundos": round(segundos, 2),
                "notas": avaliar_caso(caso, resposta),
            }
        )
        print(caso["id"], linhas[-1]["notas"], flush=True)
        time.sleep(opcoes.pausa)

    opcoes.saida.mkdir(parents=True, exist_ok=True)
    (opcoes.saida / "respostas.json").write_text(
        json.dumps(linhas, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (opcoes.saida / "relatorio.md").write_text(
        montar_relatorio(linhas), encoding="utf-8"
    )


if __name__ == "__main__":
    principal()
