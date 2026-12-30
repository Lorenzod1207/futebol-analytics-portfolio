PRAGMA foreign_keys=ON;

CREATE TABLE clubes (
    id INTEGER PRIMARY KEY,
    nome TEXT UNIQUE NOT NULL,
    divisao TEXT NOT NULL CHECK (divisao IN ('Série A', 'Série B'))
);

CREATE TABLE jogadores (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    posicao TEXT NOT NULL
);

CREATE TABLE partidas (
    id INTEGER PRIMARY KEY,
    rodada INTEGER NOT NULL,
    mandante INTEGER NOT NULL REFERENCES clubes,
    visitante INTEGER NOT NULL REFERENCES clubes,
    CHECK (mandante <> visitante)
);

CREATE TABLE atuacoes (
    partida_id INTEGER REFERENCES partidas NOT NULL,
    jogador_id INTEGER REFERENCES jogadores NOT NULL,
    clube_id INTEGER REFERENCES clubes NOT NULL,
    minutos INTEGER NOT NULL CHECK (minutos BETWEEN 1 AND 90),
    gols INTEGER NOT NULL CHECK (gols >= 0),
    assistencias INTEGER NOT NULL CHECK (assistencias >= 0),
    PRIMARY KEY (partida_id, jogador_id)
);

-- Uma linha por jogador em cada clube, mesmo após uma transferência.
CREATE VIEW desempenho AS
SELECT j.nome, c.nome AS clube, c.divisao, j.posicao,
       COUNT(*) AS jogos, SUM(a.minutos) AS minutos,
       SUM(a.gols) AS gols, SUM(a.assistencias) AS assistencias,
       ROUND(90.0 * SUM(a.gols + a.assistencias) / NULLIF(SUM(a.minutos), 0), 2) AS ga90,
       j.id AS jogador_id
FROM atuacoes a
JOIN clubes c ON c.id = a.clube_id
JOIN jogadores j ON j.id = a.jogador_id
GROUP BY j.id, c.id;
