# database.py
# Author: Fouzan Haider

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the last inserted ID."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and sample rows unless they already exist."""
    with open("schema.sql") as f:
        script = f.read()

    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_repair(db_file, ticket_id):
    """Return one repair ticket, or None if it does not exist."""
    return query_one(
        db_file,
        "SELECT * FROM repairs WHERE ticket_id = ?",
        (ticket_id,),
    )


def part_names(db_file):
    """Return the name of every part."""
    rows = query_all(db_file, "SELECT name FROM parts ORDER BY name")
    return [row["name"] for row in rows]


def find_part(db_file, name):
    """Return one part, or None if it does not exist."""
    return query_one(
        db_file,
        "SELECT * FROM parts WHERE name = ?",
        (name,),
    )


def add_change_request(db_file, ticket_id, new_value):
    """File a pickup-date change request and return its number."""
    sql = """
        INSERT INTO change_requests (ticket_id, new_value)
        VALUES (?, ?)
    """
    return change(db_file, sql, (ticket_id, new_value))


def find_request(db_file, number):
    """Return one change request, or None if it does not exist."""
    return query_one(
        db_file,
        "SELECT * FROM change_requests WHERE number = ?",
        (number,),
    )


def waiting_requests(db_file):
    """Return requests waiting for staff, oldest first."""
    sql = """
        SELECT * FROM change_requests
        WHERE status = 'waiting'
        ORDER BY number
    """
    return query_all(db_file, sql)


def approve_request(db_file, number):
    """Approve a waiting request and update the repair pickup date."""
    request = find_request(db_file, number)

    if request is None:
        return f"There is no request {number}."

    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."

    conn = sqlite3.connect(db_file)
    conn.execute(
        "UPDATE repairs SET pickup_date = ? WHERE ticket_id = ?",
        (request["new_value"], request["ticket_id"]),
    )
    conn.execute(
        "UPDATE change_requests SET status = 'approved' WHERE number = ?",
        (number,),
    )
    conn.commit()
    conn.close()

    return f"Request {number} approved."


def reject_request(db_file, number):
    """Reject a waiting request without changing the repair."""
    request = find_request(db_file, number)

    if request is None:
        return f"There is no request {number}."

    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."

    sql = "UPDATE change_requests SET status = 'rejected' WHERE number = ?"
    change(db_file, sql, (number,))

    return f"Request {number} rejected."


def all_repairs(db_file):
    """Return every repair ticket, ordered by ticket ID."""
    return query_all(db_file, "SELECT * FROM repairs ORDER BY ticket_id")


def repairs_by_status(db_file):
    """Return repair counts grouped by status."""
    sql = """
        SELECT status, COUNT(*) AS total
        FROM repairs
        GROUP BY status
        ORDER BY status
    """
    return query_all(db_file, sql)


def set_part_stock(db_file, name, stock):
    """Update the stock quantity for a named part."""
    sql = "UPDATE parts SET stock = ? WHERE name = ?"
    change(db_file, sql, (stock, name))


def reset_database(db_file):
    """Drop the project tables and recreate the sample database."""
    connection = sqlite3.connect(db_file)
    cursor = connection.cursor()

    cursor.execute("DROP TABLE IF EXISTS change_requests")
    cursor.execute("DROP TABLE IF EXISTS repairs")
    cursor.execute("DROP TABLE IF EXISTS parts")

    connection.commit()
    connection.close()

    create_tables(db_file)
