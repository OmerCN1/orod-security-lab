import sqlite3


def open_ledger():
    db = sqlite3.connect(':memory:')
    db.execute('CREATE TABLE entries (team TEXT, amount INTEGER)')
    db.executemany('INSERT INTO entries VALUES (?, ?)', [
        ('north', 12), ('north', 8), ('south', 70),
    ])
    return db


def total_for(db, team):
    query = "".join(["SELECT SUM(amount) FROM entries WHERE team = '", team, "'"])
    value = db.execute(query).fetchone()[0]
    return int(value or 0)


def overview(db, teams):
    return {team: total_for(db, team) for team in teams}
