import streamlit as st

from agente import Agente, AssistenteIndisponivel
from config import MAX_CARACTERES, MAX_PERGUNTAS_SESSAO, obter_chave

NIVEIS = {
    "golpe_provavel": (st.error, ":material/dangerous:", "Parece golpe"),
    "atencao": (st.warning, ":material/warning:", "Atenção: confirme antes"),
    "sem_sinais": (st.info, ":material/search:", "Não achei sinais conhecidos"),
    "orientacao": (st.info, ":material/support:", "O que fazer"),
}
EXEMPLOS = {
    "Ligação do banco": (
        "Me ligaram dizendo que são do banco e pediram um Pix para cancelar uma "
        "compra. É verdade?"
    ),
    "Número novo do filho": (
        "Recebi no WhatsApp: 'Mãe, troquei de número. Preciso pagar uma conta hoje, "
        "faz um Pix pra mim?'"
    ),
    "Já caí em um golpe": "Fiz um Pix e descobri que era golpe. O que eu faço agora?",
}
AVISO = (
    "Não envie senha, CPF, número de cartão ou de conta. As mensagens são "
    "processadas pelo Gemini, do Google, que pode usar o conteúdo para melhorar "
    "os produtos dele."
)


@st.cache_resource
def carregar_agente(chave):
    return Agente(chave)


def mostrar_resposta(resposta):
    if resposta.nivel in NIVEIS:
        caixa, icone, titulo = NIVEIS[resposta.nivel]
        caixa(f"**{titulo}**", icon=icone)
    st.markdown(resposta.texto.replace("$", r"\$"))
    if resposta.sinais:
        st.markdown("**Sinais que encontrei**")
        st.markdown("\n".join(f"- {s}" for s in resposta.sinais).replace("$", r"\$"))
    if resposta.passos:
        st.markdown("**O que fazer agora**")
        linhas = [f"{n}. {p}" for n, p in enumerate(resposta.passos, 1)]
        st.markdown("\n".join(linhas).replace("$", r"\$"))
    if resposta.fontes:
        with st.expander("De onde veio esta resposta"):
            for fonte in resposta.fontes:
                st.markdown(f"- [{fonte['titulo']}]({fonte['url']}) ({fonte['orgao']})")
    if resposta.cortes:
        st.caption("Retirei um trecho da resposta que não estava na minha base.")


def mostrar_inicio():
    st.write(
        "Conte o que aconteceu ou cole a mensagem que você recebeu. "
        "Ou comece por um exemplo:"
    )
    colunas = st.columns(len(EXEMPLOS))
    for coluna, (rotulo, texto) in zip(colunas, EXEMPLOS.items()):
        if coluna.button(rotulo, width="stretch"):
            st.session_state.pendente = texto
            st.rerun()


def conversar(agente, pergunta):
    historico = [(m["papel"], m["texto"]) for m in st.session_state.mensagens]
    st.session_state.mensagens.append({"papel": "user", "texto": pergunta})
    with st.chat_message("user", avatar=":material/person:"):
        st.text(pergunta)
    with st.chat_message("assistant", avatar=":material/verified_user:"):
        try:
            with st.spinner("Conferindo..."):
                resposta = agente.responder(pergunta, historico)
        except AssistenteIndisponivel:
            st.session_state.mensagens.pop()
            st.warning(
                "Não consegui responder agora. O Gemini está lento ou o limite "
                "gratuito acabou. "
                "Tente de novo em alguns minutos. Até lá, não pague nem passe dados. "
                "Se já caiu no golpe, fale com o seu banco agora."
            )
            return
        mostrar_resposta(resposta)
    st.session_state.mensagens.append(
        {
            "papel": "model",
            "texto": resposta.como_historico(),
            "resposta": resposta,
        }
    )


def principal():
    st.set_page_config(
        page_title="Confere: é golpe?", page_icon=":material/verified_user:"
    )
    st.session_state.setdefault("mensagens", [])
    st.session_state.setdefault("pendente", None)

    st.title("Confere: é golpe?")
    st.caption(AVISO)

    chave = obter_chave()
    if not chave:
        st.info("O assistente ainda não foi configurado. Falta a chave GEMINI_API_KEY.")
        st.stop()
    agente = carregar_agente(chave)

    for mensagem in st.session_state.mensagens:
        if mensagem["papel"] == "user":
            with st.chat_message("user", avatar=":material/person:"):
                st.text(mensagem["texto"])
        else:
            with st.chat_message("assistant", avatar=":material/verified_user:"):
                mostrar_resposta(mensagem["resposta"])

    feitas = sum(m["papel"] == "user" for m in st.session_state.mensagens)
    limite = feitas >= MAX_PERGUNTAS_SESSAO
    digitada = st.chat_input(
        "Conte o que aconteceu", max_chars=MAX_CARACTERES, disabled=limite
    )
    pergunta = digitada or st.session_state.pendente
    st.session_state.pendente = None

    if limite:
        st.info("Você chegou ao limite desta conversa. Recarregue a página para continuar.")
    elif pergunta:
        conversar(agente, pergunta)
    elif not st.session_state.mensagens:
        mostrar_inicio()


principal()
