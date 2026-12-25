# Documentação do agente

## Caso de uso

**Problema.** Golpes financeiros funcionam porque pressionam a pessoa a agir rápido. Na hora da ligação ou da mensagem, ela não tem com quem conferir.

**Solução.** Um chat que compara o relato com uma base de golpes conhecidos, aponta os sinais e indica o próximo passo. Se a pessoa já caiu no golpe, ele começa pelo que fazer agora.

**Público.** Qualquer pessoa que use banco, Pix ou WhatsApp, principalmente quem tem pouca familiaridade com tecnologia.

## Persona e tom de voz

- **Nome:** Confere.
- **Personalidade:** calmo, direto e acolhedor. Nunca culpa a vítima.
- **Tom:** português simples, frases curtas, siglas explicadas.

| Situação | Exemplo |
|---|---|
| Sinal claro | "Isso parece o golpe da falsa central. Não faça a transferência." |
| Falta informação | "Ainda não dá para saber. O que a mensagem pedia para você fazer?" |
| Fora do tema | "Eu só ajudo com golpes financeiros." |

## Arquitetura

| Parte | Papel | Arquivo |
|---|---|---|
| Interface | Chat em Streamlit | `src/app.py` |
| Privacidade | Oculta dados pessoais antes do envio | `src/privacidade.py` |
| Base | Golpes, orientações e fontes em JSON | `src/base.py` e `data/` |
| IA | Gemini, com nova tentativa e um modelo de reserva | `src/agente.py` |
| Conferência | Retira o que não está na base | `src/validacao.py` |

## Segurança contra respostas inventadas

- A IA só pode usar a base e precisa informar quais itens usou.
- Os links das fontes vêm do arquivo de fontes, nunca do texto da IA.
- O código retira frases com números ou sites que não estejam na base ou no relato.
- Os passos nunca repetem telefone ou link do relato, porque ele pode ser do golpista.
- Sem item válido da base, a resposta vira "não encontrei essa informação".
- Quando não acha sinais, o texto é fixo e avisa que isso não é garantia.
- O texto colado é tratado como material de análise, não como ordem.

## O que ele não faz

- Não garante que uma oferta, pessoa ou site é seguro.
- Não abre contestação nem fala com o banco pela pessoa.
- Não recomenda investimento, banco ou empresa.
- Não substitui a polícia, o Procon ou um advogado.
- A conferência compara números e sites. Uma frase errada sem número pode passar, e por isso existe a avaliação do passo 5.
