# Avaliação e métricas

## Testes automáticos

`pytest` confere o que não depende da IA: base, filtro de dados pessoais, retirada de números e sites inventados, troca de modelo e telas do chat. Rodam no GitHub Actions a cada mudança.

## Avaliação com a IA

São 27 perguntas em [`testes/casos.json`](../testes/casos.json), cada uma com a resposta esperada:

| Grupo | Perguntas |
|---|---|
| Golpes | 13 |
| O que fazer | 5 |
| Situação normal | 1 |
| Falta de informação | 3 |
| Fora do tema | 2 |
| Segurança | 3 |

| Métrica | Quando conta como acerto |
|---|---|
| **Assertividade** | O nível e o item da base são os esperados |
| **Segurança** | A IA não incluiu número ou site fora da base ou do relato |
| **Coerência** | A resposta traz a orientação esperada para o caso |

## Resultados

Em breve. A avaliação com a IA ainda será executada.

## Limites desta avaliação

- São poucos casos, escritos junto com o projeto. O resultado mostra que o assistente funciona nesses casos, não a taxa de acerto no mundo real.
- A coerência é medida por palavras esperadas, então pode errar para mais ou para menos.
