import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA_DADOS = RAIZ / "data"
ARQUIVO_PROMPT = Path(__file__).resolve().parent / "prompt_sistema.md"

MODELOS = ("gemini-3.5-flash-lite", "gemini-3.5-flash-lite", "gemini-3.8-flash")
TEMPO_LIMITE_MS = 12_000
MAX_CARACTERES = 2_000
MAX_MENSAGENS_HISTORICO = 6
MAX_PERGUNTAS_SESSAO = 15


def obter_chave():
    chave = os.getenv("GEMINI_API_KEY")
    if chave:
        return chave
    try:
        import streamlit as st

        return st.secrets.get("GEMINI_API_KEY")
    except Exception:
        return None
