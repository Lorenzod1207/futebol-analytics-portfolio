"""Cria uma temporada fictícia em SQLite e exporta a página estática."""
from pathlib import Path
import json
import random
import sqlite3

PASTA = Path(__file__).resolve().parent
CLUBES = ['Vale Azul', 'Porto do Cedro', 'Serra Dourada FC', 'União das Araucárias',
          'Atlético das Dunas', 'Vila do Farol', 'Estrela da Mata', 'Lagoa Serena']
NOMES = 'Ravi Bruno Luís Iuri César Léo Daniel André Caio Érico Raul Murilo Vítor'.split()
SOBRENOMES = 'Nobre Prado Sales Rocha Soares Reis Alves Luz'.split()
POSICOES = ['Goleiro'] + ['Defensor']*4 + ['Meio-campista']*3 + ['Atacante']*5
RODADAS = [[(0, 1), (2, 3)], [(0, 2), (3, 1)], [(3, 0), (1, 2)]]


def simular(db):
    rng = random.Random(2026)
    elencos = {}
    for clube, nome in enumerate(CLUBES):
        divisao = 'Série A' if clube < 4 else 'Série B'
        db.execute('INSERT INTO clubes VALUES (?,?,?)', (clube, nome, divisao))
        elencos[clube] = []
        for numero, posicao in enumerate(POSICOES):
            codigo = 1 + clube * len(POSICOES) + numero
            # Homônimos de propósito para testar o agrupamento pelo identificador.
            atleta = 'Ravi Nobre' if codigo == 14 else f'{NOMES[numero]} {SOBRENOMES[clube]}'
            db.execute('INSERT INTO jogadores VALUES (?,?,?)', (codigo, atleta, posicao))
            elencos[clube].append(codigo)

    partida = 0
    for rodada in range(6):
        if rodada == 3:
            # Dois atacantes trocam de divisão no returno.
            elencos[0][8], elencos[4][8] = elencos[4][8], elencos[0][8]
        for base in (0, 4):
            for a, b in RODADAS[rodada % 3]:
                casa, fora = (a, b) if rodada < 3 else (b, a)
                partida += 1
                db.execute('INSERT INTO partidas VALUES (?,?,?,?)',
                           (partida, rodada+1, base+casa, base+fora))
                for clube in (base+casa, base+fora):
                    simular_time(db, rng, partida, clube, elencos[clube])


def simular_time(db, rng, jogo, clube, elenco):
    # Dois atacantes são substituídos no minuto 60.
    gols, passes = [0]*13, [0]*13
    for _ in range(rng.choice([0, 1, 1, 2, 2, 3, 4])):
        campo = list(range(9)) + ([9, 10] if rng.randrange(90) < 60 else [11, 12])
        autor = rng.choices(campo, weights=[0, 1, 1, 1, 1, 3, 3, 3, 6, 5, 5])[0]
        gols[autor] += 1
        if rng.random() < 0.75:
            passes[rng.choice([k for k in campo if k != autor])] += 1
    minutos = [90]*9 + [60, 60, 30, 30]
    db.executemany('INSERT INTO atuacoes VALUES (?,?,?,?,?,?)',
                   [(jogo, jogador, clube, minutos[k], gols[k], passes[k])
                    for k, jogador in enumerate(elenco)])


def validar(db):
    if db.execute('PRAGMA foreign_key_check').fetchall():
        raise ValueError('Vínculo inválido entre tabelas')
    falhas = db.execute("""
        SELECT p.id FROM partidas p LEFT JOIN atuacoes a ON a.partida_id = p.id
        GROUP BY p.id HAVING COUNT(a.jogador_id) <> 26
        OR SUM(CASE WHEN a.clube_id = p.mandante THEN a.minutos ELSE 0 END) <> 990
        OR SUM(CASE WHEN a.clube_id = p.visitante THEN a.minutos ELSE 0 END) <> 990
    """).fetchall()
    if falhas:
        raise ValueError(f'Minutos inconsistentes nas partidas {falhas}')


def main():
    destino = PASTA / 'demo.sqlite'
    if destino.exists():
        raise SystemExit('demo.sqlite já existe. Mova esse arquivo antes de gerar outra cópia.')
    db = sqlite3.connect(':memory:')
    db.executescript((PASTA / 'schema.sql').read_text(encoding='utf-8'))
    with db:
        simular(db)
        validar(db)
    linhas = db.execute('SELECT * FROM desempenho ORDER BY jogador_id, clube').fetchall()
    arquivo = sqlite3.connect(destino)
    db.backup(arquivo)
    arquivo.close()
    db.close()
    html = (PASTA / 'modelo.html').read_text(encoding='utf-8')
    dados = json.dumps(linhas, ensure_ascii=False).replace('<', r'\u003c')
    (PASTA / 'index.html').write_text(html.replace('DATA_HERE', dados), encoding='utf-8')
    print('Banco e página gerados com dados fictícios.')


if __name__ == '__main__':
    main()
