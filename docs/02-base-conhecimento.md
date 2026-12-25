# Base de conhecimento

O desafio traz dados fictícios de um cliente de banco. Como o tema aqui é outro, montei uma base própria com informações públicas.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `data/golpes.json` | 22 golpes: como funciona, sinais e o que fazer |
| `data/orientacoes.json` | 10 orientações: Pix, cartão, senha vazada, reclamações e outras |
| `data/fontes.json` | 12 fontes, com órgão e link |

## Fontes

As informações vêm de Ministério da Justiça, Banco Central, CVM, CERT.br, Senado Verifica, Agência Brasil, Febraban, Serasa e CVV. Foram consultadas em dezembro de 2026.

O texto foi resumido e reescrito em linguagem simples. O glossário do Ministério da Justiça descreve os golpes, mas não diz como se proteger. Nesses casos, os sinais e passos foram escritos a partir da orientação geral do CERT.br: desconfiar da pressa, não pagar adiantado e confirmar por um canal oficial.

## Como a base chega na IA

A base inteira entra nas instruções do modelo a cada pergunta. Ela é pequena, com menos de 15 mil caracteres, então não precisei de busca por similaridade nem de banco vetorial. Isso evita um erro comum: a busca não trazer o trecho certo.

Exemplo de item já formatado:

```
[pix_med] Como tentar recuperar um Pix (MED)
- O MED é o Mecanismo Especial de Devolução do Pix
- O pedido é feito no próprio aplicativo do banco ou pelos canais oficiais dele
- O prazo é de até 80 dias a partir da data do Pix, mas quanto antes, maior a chance
```

O código entre colchetes é o que a IA devolve para dizer o que usou. É ele que liga a resposta às fontes.
