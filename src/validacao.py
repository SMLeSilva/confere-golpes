import re

ENDERECO = re.compile(
    r"https?://\S+|www\.\S+|\b[\w-]+(?:\.[\w-]+)*\.(?:com|org|net|gov|br|io|app)\b\S*",
    re.IGNORECASE,
)
NUMERO = re.compile(r"\d+(?:[.,\s-]\d+)*")
FRASE = re.compile(r"(?<=[.!?])\s+")
MARCADOR = re.compile(r"^\s*(?:\d+[.)]\s+|[-*•]\s+)")


GARANTIA = re.compile(
    r"leg[ií]tim|\b(?:é|está|parece)(?: ser)? segur|pode (?:confiar|ficar tranquil)"
    r"|não (?:é|parece)(?: ser)?(?: um)? golpe",
    re.IGNORECASE,
)
TAMANHO_TELEFONE = 7


def promete_seguranca(texto):
    return GARANTIA.search(texto) is not None


def _numeros(texto):
    trechos = (re.sub(r",00$", "", trecho) for trecho in NUMERO.findall(texto))
    return {re.sub(r"\D", "", trecho) for trecho in trechos}


def _enderecos(texto):
    return {
        re.sub(r"^(?:https?://)?(?:www\.)?", "", trecho.lower()).rstrip("/.,;:!?)\"'")
        for trecho in ENDERECO.findall(texto)
    }


def frase_confiavel(frase, base, relato):
    if _enderecos(frase) - _enderecos(base) - _enderecos(relato):
        return False
    return not _numeros(frase) - _numeros(base) - _numeros(relato)


def passo_confiavel(passo, base, relato):
    if _enderecos(passo) - _enderecos(base):
        return False
    valores = {n for n in _numeros(relato) if len(n) < TAMANHO_TELEFONE}
    return not _numeros(passo) - _numeros(base) - valores


def limpar_texto(texto, base, relato):
    paragrafos, cortes = [], 0
    for paragrafo in filter(None, map(str.strip, texto.split("\n"))):
        frases = FRASE.split(paragrafo)
        mantidas = [f for f in frases if frase_confiavel(f, base, relato)]
        cortes += len(frases) - len(mantidas)
        if mantidas:
            paragrafos.append(" ".join(mantidas))
    return "\n\n".join(paragrafos), cortes


def limpar_lista(linhas, base, relato, confiavel=frase_confiavel):
    linhas = [MARCADOR.sub("", linha).strip() for linha in linhas]
    linhas = [linha for linha in linhas if linha]
    mantidas = [linha for linha in linhas if confiavel(linha, base, relato)]
    return mantidas, len(linhas) - len(mantidas)
