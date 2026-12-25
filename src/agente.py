from dataclasses import dataclass, field
from typing import Literal

from google import genai
from google.genai import errors, types
from pydantic import BaseModel, ValidationError

from base import carregar_base
from config import (
    ARQUIVO_PROMPT,
    MAX_CARACTERES,
    MAX_MENSAGENS_HISTORICO,
    MODELOS,
    TEMPO_LIMITE_MS,
)
from privacidade import ocultar_dados
from validacao import (
    limpar_lista,
    limpar_texto,
    passo_confiavel,
    promete_seguranca,
)

NIVEIS_SEM_BASE = ("falta_informacao", "fora_do_tema")
SEM_RESPOSTA_SEGURA = (
    "Não encontrei essa informação na minha base, então prefiro não arriscar. "
    "Enquanto isso, não pague, não passe dados e confirme a situação pelo canal "
    "oficial da empresa ou do banco."
)

SEM_GARANTIA = (
    "Não encontrei sinais de golpe no que você contou, mas isso não garante que "
    "está tudo certo. Na dúvida, confirme pelo canal oficial antes de pagar ou "
    "passar dados."
)


class Analise(BaseModel):
    nivel: Literal[
        "golpe_provavel",
        "atencao",
        "sem_sinais",
        "orientacao",
        "falta_informacao",
        "fora_do_tema",
    ]
    resposta: str
    sinais: list[str]
    passos: list[str]
    itens_usados: list[str]


@dataclass
class Resposta:
    nivel: str
    texto: str
    sinais: list = field(default_factory=list)
    passos: list = field(default_factory=list)
    itens: list = field(default_factory=list)
    fontes: list = field(default_factory=list)
    cortes: int = 0
    modelo: str = ""

    def como_historico(self):
        return "\n".join([self.texto, *(f"- {passo}" for passo in self.passos)])


class AssistenteIndisponivel(Exception):
    pass


class Agente:
    def __init__(self, chave=None, cliente=None, modelos=MODELOS):
        self.base = carregar_base()
        self.modelos = modelos
        self.cliente = cliente or genai.Client(
            api_key=chave,
            http_options=types.HttpOptions(timeout=TEMPO_LIMITE_MS),
        )
        self.instrucoes = ARQUIVO_PROMPT.read_text(encoding="utf-8").replace(
            "{base}", self.base.texto()
        )

    def responder(self, pergunta, historico=()):
        pergunta = ocultar_dados(pergunta.strip()[:MAX_CARACTERES])
        conversa = [
            (papel, ocultar_dados(texto))
            for papel, texto in list(historico)[-MAX_MENSAGENS_HISTORICO:]
        ]
        analise, modelo = self._consultar(self._montar_conteudo(pergunta, conversa))
        relatos = [texto for papel, texto in conversa if papel == "user"]
        return self._validar(analise, modelo, [*relatos, pergunta])

    def _montar_conteudo(self, pergunta, conversa):
        while conversa and conversa[0][0] != "user":
            conversa = conversa[1:]
        mensagens = [*conversa, ("user", pergunta)]
        return [
            types.Content(
                role=papel,
                parts=[
                    types.Part(
                        text=f"<relato>\n{texto}\n</relato>"
                        if papel == "user"
                        else texto
                    )
                ],
            )
            for papel, texto in mensagens
        ]

    def _consultar(self, conteudo):
        configuracao = types.GenerateContentConfig(
            system_instruction=self.instrucoes,
            response_mime_type="application/json",
            response_schema=Analise,
        )
        ultimo_erro = None
        for modelo in self.modelos:
            try:
                retorno = self.cliente.models.generate_content(
                    model=modelo, contents=conteudo, config=configuracao
                )
                return Analise.model_validate_json(retorno.text or ""), modelo
            except (errors.APIError, ValidationError, OSError) as erro:
                ultimo_erro = erro
            except Exception as erro:
                if "timeout" not in type(erro).__name__.lower():
                    raise
                ultimo_erro = erro
        raise AssistenteIndisponivel(str(ultimo_erro)) from ultimo_erro

    def _validar(self, analise, modelo, relatos):
        itens = [i for i in dict.fromkeys(analise.itens_usados) if i in self.base.itens]
        if analise.nivel in NIVEIS_SEM_BASE:
            itens = []
        base, relato = self.base.texto(), "\n".join(relatos)
        texto, cortes_texto = limpar_texto(analise.resposta, base, relato)
        sinais, cortes_sinais = limpar_lista(analise.sinais, base, relato)
        passos, cortes_passos = limpar_lista(
            analise.passos, base, relato, passo_confiavel
        )
        cortes = cortes_texto + cortes_sinais + cortes_passos

        sem_apoio = analise.nivel not in NIVEIS_SEM_BASE and not itens
        if sem_apoio or not texto:
            return Resposta(
                "falta_informacao", SEM_RESPOSTA_SEGURA, cortes=cortes, modelo=modelo
            )
        if analise.nivel == "sem_sinais" and promete_seguranca(texto):
            texto = SEM_GARANTIA
        return Resposta(
            nivel=analise.nivel,
            texto=texto,
            sinais=sinais,
            passos=passos,
            itens=itens,
            fontes=self.base.fontes_dos_itens(itens),
            cortes=cortes,
            modelo=modelo,
        )
