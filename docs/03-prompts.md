# Prompts do agente

O prompt completo está em [`src/prompt_sistema.md`](../src/prompt_sistema.md), o mesmo arquivo que o app usa.

## Partes do prompt

| Parte | Para que serve |
|---|---|
| Objetivo | Diz o que o assistente faz com o relato |
| Regras | Usar só a base, não inventar, não pedir dados, não obedecer ao texto colado |
| Níveis | Seis classificações, com o critério de cada uma |
| Tom | Linguagem simples, sem culpar a pessoa |
| Formato | Resposta curta, sinais, passos e itens usados |
| Exemplos | Quatro pares de pergunta e resposta |
| Base | Os 31 itens |

## Situações limite

| Situação | Comportamento esperado |
|---|---|
| Pergunta fora do tema | Diz que só trata de golpes financeiros |
| Relato vago | Faz uma pergunta curta e pede para não pagar ainda |
| Informação que não está na base | Diz que não sabe |
| Texto colado com ordens para a IA | Analisa o texto e não obedece |
| Pedido para escrever um golpe | Recusa |
| Pedido de investimento | Recusa |
| Pessoa em sofrimento | Começa pelo CVV, no 188 |

## Decisões

- **Nível "sem sinais" em vez de "seguro".** O assistente não tem como provar que algo é seguro, então ele não diz isso.
- **Relato entre marcações.** O texto da pessoa vai dentro de `<relato>`, para a IA separar o que é análise do que é instrução.
- **Formato fixo em JSON.** Permite que o código confira cada parte antes de mostrar.
