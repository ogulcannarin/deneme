# Mini Veritabanı Motoru

A small disk-backed database engine written in Python 3.10 with a SQL text interface.

## Usage

    from mini_db_engine import Database, product_title

    db = Database('/tmp/example.log')
    db.create_table('users', ['id', 'name', 'age'])
    db.create_index('users', 'name')
    db.execute("INSERT INTO users (age, name, id) VALUES (30, 'Ali', 1)")  # returns 1
    db.execute('SELECT * FROM users')  # [(1, 'Ali', 30)]
    db.close()

If the path is a directory, the log is stored in minidb.log inside it.

## Supported SQL

- INSERT INTO table [(cols)] VALUES (literals)
- UPDATE table SET col = literal [, ...] [WHERE conditions]
- DELETE FROM table [WHERE conditions]
- SELECT * | cols FROM table [WHERE conditions]
- CREATE INDEX [name] ON table (column)
- CREATE TABLE table (cols)
- Conditions: column OP literal joined by AND, with OP in =, !=, <, <=, >, >=
- Literals: integers, single-quoted strings ('' escapes a quote), NULL

Unsupported or malformed text raises ValueError.

## Durability

Every data-changing statement is validated, appended to a write-ahead log with a CRC32 checksum and a newline commit marker, fsync'd, and only then applied in memory. On open the log is replayed; an incomplete or corrupt trailing record is discarded and the file is truncated to the last complete statement.

## Indexes

CREATE INDEX builds an in-memory value-to-row map for one column. Indexes are updated on every INSERT, UPDATE and DELETE and rebuilt during recovery. They are used for equality conditions only.
