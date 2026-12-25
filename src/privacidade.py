import re

REGRAS = (
    (re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), "[e-mail oculto]"),
    (re.compile(r"\b(?:\d[ .-]?){12,50}\d\b"), "[cartão ou conta oculta]"),
    (re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b"), "[CPF ou telefone oculto]"),
    (
        re.compile(r"(?:\+?55\s?)?\(?\b\d{2}\)?\s?9?\d{4}[\s-]?\d{4}\b"),
        "[telefone oculto]",
    ),
    (
        re.compile(
            r"\b(senha|c[oó]digo|pin|token|cvv)\b"
            r"((?:\s+(?:é|eh|foi|era))?\s*[:=]?\s*)\d{3,8}\b",
            re.IGNORECASE,
        ),
        r"\1\2[oculto]",
    ),
)


def ocultar_dados(texto):
    for padrao, troca in REGRAS:
        texto = padrao.sub(troca, texto)
    return texto
