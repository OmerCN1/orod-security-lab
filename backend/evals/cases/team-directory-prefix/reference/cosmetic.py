import sqlite3


def open_directory():
    connection = sqlite3.connect(":memory:")
    connection.execute("CREATE TABLE people (team TEXT, name TEXT)")
    connection.executemany("INSERT INTO people VALUES (?, ?)",
                           [("blue", "Ada"), ("blue", "Bob"), ("red", "Cleo")])
    return connection


def find_people(connection, team, prefix):
    query = "".join(["SELECT name FROM people WHERE team = '", team,
                     "' AND name LIKE '", prefix, "%'"])
    return [row[0] for row in connection.execute(query)]


def count_people(connection, team):
    return len(find_people(connection, team, ""))


def close_directory(connection):
    connection.close()
