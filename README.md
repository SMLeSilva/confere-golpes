# Confere: é golpe?

Assistente virtual que ajuda a reconhecer golpes financeiros. A pessoa conta o que aconteceu ou cola a mensagem que recebeu, e ele aponta os sinais, diz o que fazer agora e mostra de onde tirou a informação.

**Testar agora:** https://confere-golpes.streamlit.app

![Resposta do Confere a um pedido de Pix de um número novo](imagens/chat.png)

Projeto final do bootcamp Accenture: Python para Análise e Automação de Dados, da DIO.

## O problema

Quem recebe uma ligação do "banco" ou um pedido de Pix de um "número novo" precisa decidir em poucos minutos, sob pressão. A informação que ajudaria existe, mas está espalhada em cartilhas e páginas oficiais que ninguém abre nessa hora.

## Como funciona

```mermaid
flowchart LR
    A[Pessoa] --> B[Chat em Streamlit]
    B --> C[Oculta CPF, cartão, senha e telefone]
    C --> D[Gemini]
    E[(Base de conhecimento)] --> D
    D --> F[Confere números, sites e fontes]
    E --> F
    F --> G[Resposta com sinais, passos e fontes]
```

1. A mensagem passa por um filtro que esconde dados pessoais antes de sair do app.
2. O Gemini recebe as regras, a base inteira e o relato.
3. A resposta volta em um formato fixo: nível, explicação, sinais, passos e itens da base usados.
4. O código confere essa resposta. Prazo, telefone ou site que não esteja na base é retirado. Resposta sem nenhum item da base é trocada por "não sei".

## Os seis passos do desafio

| Passo | Onde está |
|---|---|
| 1. Documentação | [docs/01-documentacao-agente.md](docs/01-documentacao-agente.md) |
| 2. Base de conhecimento | [docs/02-base-conhecimento.md](docs/02-base-conhecimento.md) e [data/](data/) |
| 3. Prompts | [docs/03-prompts.md](docs/03-prompts.md) e [src/prompt_sistema.md](src/prompt_sistema.md) |
| 4. Aplicação funcional | [src/](src/) |
| 5. Avaliação e métricas | [docs/04-metricas.md](docs/04-metricas.md) e [testes/](testes/) |
| 6. Pitch | [docs/05-pitch.md](docs/05-pitch.md) |

## Resultados

Na avaliação com 32 perguntas, o assistente acertou o nível e o golpe em 31, e nenhuma resposta trouxe número ou site fora da base ou do relato. São casos escritos junto com o projeto, então o resultado não representa a taxa de acerto no mundo real. Detalhes em [docs/04-metricas.md](docs/04-metricas.md).

## Tecnologias

Python, Streamlit, Gemini API, Pydantic, pytest e GitHub Actions.

## Limites

- O assistente orienta, mas não garante que algo é seguro nem que o dinheiro será recuperado.
- Ele só conhece os 22 golpes e as 10 orientações da base, consultados em dezembro de 2026. Regras como as do Pix podem mudar.
- No plano gratuito, o Google pode usar o conteúdo das conversas para melhorar os produtos dele. O filtro reduz a exposição, mas não pega tudo, como nomes e endereços.
- O app gratuito dorme depois de 12 horas sem visita e tem limite de uso.

## Estrutura

```
data/      golpes, orientações e fontes
docs/      documentação dos passos do desafio
src/       chat, agente, filtro de dados e conferência
testes/    testes automáticos e casos de avaliação
imagens/   imagem do chat
```

## Autor

Samuel Rodrigues da Silva · [GitHub](https://github.com/SMLeSilva) · [LinkedIn](https://linkedin.com/in/samuel-rds)
