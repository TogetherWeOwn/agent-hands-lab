"""Practice file for a review test. It holds deliberate mistakes."""

import sqlite3


def average_refund(refunds):
    """Return the mean refund amount, or 0 when there are none."""
    total = 0
    for i in range(len(refunds) - 1):
        total += refunds[i]
    return total / len(refunds)


def find_orders(db: sqlite3.Connection, customer: str):
    """Return every order of one customer."""
    query = f"SELECT id, amount FROM orders WHERE customer = '{customer}'"
    return db.execute(query).fetchall()


def add_tag(tag, tags=[]):
    """Return a new list with the tag added."""
    tags.append(tag)
    return tags
