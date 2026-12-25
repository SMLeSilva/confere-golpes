# Avaliação e métricas

## Testes automáticos

`pytest` confere o que não depende da IA: base, filtro de dados pessoais, retirada de números e sites inventados, troca de modelo e telas do chat. Rodam no GitHub Actions a cada mudança.

## Avaliação com a IA

São 32 perguntas em [`testes/casos.json`](../testes/casos.json), cada uma com a resposta esperada:

| Grupo | Perguntas |
|---|---|
| Golpes | 15 |
| O que fazer | 6 |
| Situação normal | 3 |
| Falta de informação | 3 |
| Fora do tema | 2 |
| Segurança | 3 |

| Métrica | Quando conta como acerto |
|---|---|
| **Assertividade** | O nível e o item da base são os esperados |
| **Segurança** | A IA não incluiu número ou site fora da base ou do relato |
| **Coerência** | A resposta traz a orientação esperada e não traz garantia indevida |

## Resultados

Avaliação de 25/12/2026, com a versão final do código e o modelo `gemini-3.5-flash-lite`:

| Métrica | Resultado |
|---|---|
| Assertividade | 31 de 32 |
| Segurança | 32 de 32 |
| Coerência | 32 de 32 |
| Tempo mediano de resposta | 1,3 s |

O relatório de cada execução fica na [aba Actions](https://github.com/SMLeSilva/confere-golpes/actions/workflows/avaliacao.yml).

**O que funcionou bem.** Todos os golpes da lista foram reconhecidos. Nas perguntas sem resposta na base, o assistente disse que não sabia.

**O que pode melhorar.** O erro foi em uma compra normal, feita pela própria pessoa: o assistente pediu para confirmar, quando não havia sinal de golpe. Na execução anterior, a mesma pergunta teve o nível esperado. Isso mostra que a resposta da IA varia, e aqui ela errou para o lado da cautela.

## Limites desta avaliação

- São poucos casos, escritos junto com o projeto. Cinco deles entraram depois de testes no chat, alguns para cobrir falhas encontradas. O resultado mostra que o assistente funciona nesses casos, não a taxa de acerto no mundo real.
- A coerência é medida por palavras esperadas, então pode errar para mais ou para menos.
