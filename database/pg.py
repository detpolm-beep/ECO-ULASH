"""Thin aiosqlite-like layer over asyncpg (PostgreSQL via DATABASE_URL)."""
import os
import asyncpg

_pool = None


async def get_pool():
    global _pool
    if _pool is None:
        dsn = os.environ["DATABASE_URL"]
        _pool = await asyncpg.create_pool(dsn, min_size=1, max_size=5)
    return _pool


def _translate(sql: str) -> str:
    out, n = [], 0
    for ch in sql:
        if ch == "?":
            n += 1
            out.append("$%d" % n)
        else:
            out.append(ch)
    return "".join(out)


class _Result:
    def __init__(self, sql, params):
        self._sql, self._params = _translate(sql), tuple(params or ())
        self._rows = None

    async def _run(self):
        pool = await get_pool()
        if self._sql.lstrip().upper().startswith("SELECT"):
            self._rows = await pool.fetch(self._sql, *self._params)
        else:
            await pool.execute(self._sql, *self._params)
            self._rows = []
        return self

    def __await__(self):
        return self._run().__await__()

    async def __aenter__(self):
        return await self._run()

    async def __aexit__(self, *exc):
        return False

    async def fetchone(self):
        return self._rows[0] if self._rows else None

    async def fetchall(self):
        return list(self._rows)


class _Conn:
    row_factory = None  # asyncpg records already support row["name"] and row[0]

    def execute(self, sql, params=()):
        return _Result(sql, params)

    async def commit(self):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False


def connect():
    return _Conn()
