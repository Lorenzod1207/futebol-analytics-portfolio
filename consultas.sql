-- 1. Quais atacantes da Série B somaram mais gols e assistências por 90 minutos?
SELECT nome, clube, minutos, gols, assistencias, ga90
FROM desempenho
WHERE divisao = 'Série B' AND posicao = 'Atacante' AND minutos >= 270
ORDER BY ga90 DESC, minutos DESC, nome;

-- 2. Quais jogadores atuaram nas duas divisões?
SELECT jogador_id, nome, GROUP_CONCAT(clube, ' / ') AS clubes,
       SUM(jogos) AS jogos, SUM(gols) AS gols
FROM desempenho
GROUP BY jogador_id, nome
HAVING COUNT(DISTINCT divisao) = 2;

-- 3. Quais nomes pertencem a mais de uma pessoa?
SELECT nome, COUNT(DISTINCT jogador_id) AS pessoas, GROUP_CONCAT(DISTINCT jogador_id) AS ids
FROM desempenho
GROUP BY nome
HAVING COUNT(DISTINCT jogador_id) > 1;
