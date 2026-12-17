"""Tiny checkout service. Build with zipapp and run the resulting .pyz file."""
import json
from concurrent.futures import ThreadPoolExecutor
from queue import Empty, Queue
import sqlite3
import sys
import zipfile
from threading import Barrier


def checkout_wave(pool_size, shoppers):
    # Every shopper tries to hold one connection during the same booking window.
    # A barrier makes the overlap reproducible, independent of processor speed.
    pool = Queue()
    db = sqlite3.connect(":memory:", check_same_thread=False)
    db.execute("CREATE TABLE tickets (id INTEGER PRIMARY KEY)")
    db.executemany("INSERT INTO tickets VALUES (?)", [(i,) for i in range(shoppers)])
    db.commit()
    for _ in range(min(pool_size, shoppers)):
        conn = sqlite3.connect(":memory:", check_same_thread=False)
        db.backup(conn)
        pool.put(conn)
    db.close()
    window = Barrier(shoppers, timeout=8)

    def reserve(ticket):
        try:
            conn = pool.get_nowait()
        except Empty:
            conn = None
        try:
            window.wait()
            if conn is None:
                return False
            found = conn.execute("SELECT id FROM tickets WHERE id=?", (ticket,)).fetchone()
            return found is not None
        finally:
            if conn is not None:
                pool.put(conn)

    try:
        with ThreadPoolExecutor(max_workers=shoppers) as workers:
            served = sum(workers.map(reserve, range(shoppers)))
        return {"shoppers": shoppers, "served": served, "missed": shoppers - served}
    finally:
        while not pool.empty():
            pool.get_nowait().close()


if __name__ == "__main__":
    with zipfile.ZipFile(sys.argv[0]) as app:
        pool_size = json.loads(app.read("infra.json"))["pool"]
    shoppers = int(sys.argv[1])
    if not (1 <= pool_size <= 64 and 1 <= shoppers <= 32):
        raise SystemExit("Capacity or wave size outside lab limits")
    print(json.dumps(checkout_wave(pool_size, shoppers)))
