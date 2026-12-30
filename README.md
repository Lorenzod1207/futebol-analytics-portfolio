# Futebol em dados

Como comparar dois atacantes que jogaram quantidades diferentes de minutos? Este projeto de portfólio usa Python, SQLite e JavaScript para explorar essa pergunta em uma temporada simulada de duas divisões.

**Todos os dados são fictícios.** A demonstração reúne 104 jogadores, 8 clubes e 24 partidas. Os nomes são ilustrativos. Não há conexão com uma API ou dados de atletas reais.

## Experimente

Abra `index.html` no navegador. Para comparar atacantes, selecione a Série B, escolha a posição Atacante e marque o mínimo de 270 minutos. Clique em um título de coluna para ordenar os resultados.

| Atleta fictício | Minutos | Gols | Assistências | G+A por 90 min |
|---|---:|---:|---:|---:|
| Raul Reis | 360 | 3 | 1 | 1,00 |
| Caio Nobre | 270 | 2 | 1 | 1,00 |
| Caio Alves | 540 | 3 | 2 | 0,83 |

Caio Alves teve mais participações em gols no total. Raul Reis e Caio Nobre empataram em participações por 90 minutos. A diferença mostra por que vale observar a taxa e os minutos juntos. Os 270 minutos equivalem a três jogos completos e são um corte ilustrativo. A simulação é curta e não considera força do adversário ou estilo de jogo.

## Como a consulta funciona

A tabela `atuacoes` liga uma partida a um atleta e ao clube que ele defendeu naquele jogo. A visão `desempenho` soma os minutos e as contribuições por atleta e clube antes de calcular a taxa.

```sql
SELECT nome, clube, minutos, gols, assistencias, ga90
FROM desempenho
WHERE divisao = 'Série B' AND posicao = 'Atacante' AND minutos >= 270
ORDER BY ga90 DESC, minutos DESC, nome;
```

A fórmula é `90 × (gols + assistências) / minutos`. Em caso de empate, a tabela inicial mostra primeiro quem acumulou mais minutos.

## Dois testes de identidade

- Busque **Caio Nobre**. O mesmo ID aparece em dois clubes porque ele mudou de divisão entre o turno e o returno.
- Busque **Ravi Nobre**. Dois IDs aparecem com o mesmo nome. Agrupar por nome misturaria o histórico de duas pessoas.

## Reproduza localmente

Com Python 3.10 ou superior, abra um terminal na pasta do projeto e execute o comando abaixo. O código usa apenas a biblioteca padrão.

```sh
python demo.py
```

O script cria `demo.sqlite` e atualiza `index.html` com os resultados da simulação. Se o banco já existir, mova-o antes de executar novamente. Abra o arquivo SQLite em um editor compatível e execute as consultas de `consultas.sql` uma de cada vez.

- `schema.sql` define as tabelas, chaves e a visão de desempenho.
- `demo.py` simula as rodadas, valida os vínculos e confere 990 minutos por equipe em cada partida.
- `modelo.html` contém a interface usada para gerar a página. Edite esse modelo se quiser preservar as mudanças ao gerar novamente.
- `index.html` inclui os resultados e funciona offline.

Projeto de estudo desenvolvido com assistência de IA.
