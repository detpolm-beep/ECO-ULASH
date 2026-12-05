import aiosqlite
import os

DB_PATH = "/tmp/ecoulash.db" if os.path.exists("/tmp") else "ecoulash.db"


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id    INTEGER UNIQUE NOT NULL,
                username   TEXT,
                full_name  TEXT,
                phone      TEXT,
                birth_date TEXT,
                age        INTEGER,
                lang       TEXT DEFAULT NULL,
                role       TEXT DEFAULT 'user',
                joined_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active  INTEGER DEFAULT 1,
                photo_id   TEXT
            )
        """)
        for col, coltype in [
            ("lang", "TEXT DEFAULT NULL"),
            ("birth_date", "TEXT"),
            ("age", "INTEGER"),
            ("photo_id", "TEXT"),
            ("region", "TEXT"),
            ("city", "TEXT"),
            ("address", "TEXT"),
        ]:
            try:
                await db.execute("ALTER TABLE users ADD COLUMN {} {}".format(col, coltype))
            except Exception:
                pass

        await db.execute("""
            CREATE TABLE IF NOT EXISTS donations (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                donor_id    INTEGER NOT NULL,
                item_name   TEXT NOT NULL,
                quantity    INTEGER DEFAULT 1,
                description TEXT,
                status      TEXT DEFAULT 'pending',
                created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER NOT NULL,
                item_name   TEXT NOT NULL,
                quantity    INTEGER DEFAULT 1,
                description TEXT,
                status      TEXT DEFAULT 'pending',
                created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS volunteers (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id       INTEGER UNIQUE NOT NULL,
                skills        TEXT,
                availability  TEXT,
                registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS volunteer_applications (
                id                  INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id             INTEGER NOT NULL,
                full_name           TEXT NOT NULL,
                birth_date          TEXT NOT NULL,
                location            TEXT NOT NULL,
                phone               TEXT NOT NULL,
                telegram_username   TEXT NOT NULL,
                workplace           TEXT NOT NULL,
                directions          TEXT NOT NULL,
                has_experience      TEXT NOT NULL,
                experience_desc     TEXT,
                motivation          TEXT NOT NULL,
                time_availability   TEXT NOT NULL,
                languages           TEXT,
                status              TEXT DEFAULT 'pending',
                created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS analytics (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                user_id    INTEGER,
                data       TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()


# ── Foydalanuvchilar ──────────────────────────────────────────────────────────

async def add_user(user_id: int, username: str, full_name: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, username, full_name) VALUES (?,?,?)",
            (user_id, username, full_name)
        )
        await db.commit()


async def get_user(user_id: int):
    """
    Dict-like row qaytaradi.
    Ustunlar: id, user_id, username, full_name, phone,
              birth_date, age, lang, role, joined_at, is_active, photo_id
    """
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM users WHERE user_id = ?", (user_id,)
        ) as cur:
            return await cur.fetchone()


async def get_user_lang(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT lang FROM users WHERE user_id = ?", (user_id,)
        ) as cur:
            row = await cur.fetchone()
            if not row:
                return None
            return row[0] if row[0] else None


async def set_user_lang(user_id: int, lang: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET lang = ? WHERE user_id = ?", (lang, user_id)
        )
        await db.commit()


async def get_all_users():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT user_id, username, full_name, phone, birth_date, age FROM users WHERE is_active=1"
        ) as cur:
            return await cur.fetchall()


async def get_all_active_user_ids():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT user_id FROM users WHERE is_active=1") as cur:
            rows = await cur.fetchall()
            return [r[0] for r in rows]


async def update_user_info(user_id: int, first_name: str, last_name: str,
                           phone: str, birth_date: str = None, age: int = None,
                           region: str = None, city: str = None, address: str = None):
    full_name = "{} {}".format(first_name, last_name)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET full_name=?, phone=?, birth_date=?, age=?, region=?, city=?, address=? WHERE user_id=?",
            (full_name, phone, birth_date, age, region, city, address, user_id)
        )
        await db.commit()


async def update_user_photo(user_id: int, photo_id: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET photo_id = ? WHERE user_id = ?",
            (photo_id, user_id)
        )
        await db.commit()


# ── Ehsonlar ──────────────────────────────────────────────────────────────────

async def add_donation(donor_id: int, item_name: str, quantity: int, description: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO donations (donor_id,item_name,quantity,description) VALUES (?,?,?,?)",
            (donor_id, item_name, quantity, description)
        )
        await db.commit()


async def get_donations(status: str = None):
    async with aiosqlite.connect(DB_PATH) as db:
        if status:
            async with db.execute(
                "SELECT * FROM donations WHERE status=? ORDER BY created_at DESC", (status,)
            ) as cur:
                return await cur.fetchall()
        async with db.execute("SELECT * FROM donations ORDER BY created_at DESC") as cur:
            return await cur.fetchall()


# ── Yordam so'rovlari ─────────────────────────────────────────────────────────

async def add_request(user_id: int, item_name: str, quantity: int, description: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO requests (user_id,item_name,quantity,description) VALUES (?,?,?,?)",
            (user_id, item_name, quantity, description)
        )
        await db.commit()


async def get_requests(status: str = None):
    async with aiosqlite.connect(DB_PATH) as db:
        if status:
            async with db.execute(
                "SELECT * FROM requests WHERE status=? ORDER BY created_at DESC", (status,)
            ) as cur:
                return await cur.fetchall()
        async with db.execute("SELECT * FROM requests ORDER BY created_at DESC") as cur:
            return await cur.fetchall()


# ── Ko'ngillilar ──────────────────────────────────────────────────────────────

async def add_volunteer(user_id: int, skills: str, availability: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO volunteers (user_id,skills,availability) VALUES (?,?,?)",
            (user_id, skills, availability)
        )
        await db.commit()


async def get_all_volunteers():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("""
            SELECT v.user_id, u.full_name, u.phone, v.skills, v.availability
            FROM volunteers v
            LEFT JOIN users u ON v.user_id = u.user_id
            ORDER BY v.registered_at DESC
        """) as cur:
            return await cur.fetchall()


# ── Statistika ────────────────────────────────────────────────────────────────

async def log_event(event_type: str, user_id: int = None, data: str = None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO analytics (event_type,user_id,data) VALUES (?,?,?)",
            (event_type, user_id, data)
        )
        await db.commit()


async def get_stats():
    async with aiosqlite.connect(DB_PATH) as db:
        stats = {}
        async with db.execute("SELECT COUNT(*) FROM users WHERE is_active=1") as c:
            stats["total_users"] = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM donations") as c:
            stats["total_donations"] = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM donations WHERE status='pending'") as c:
            stats["pending_donations"] = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM requests") as c:
            stats["total_requests"] = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM requests WHERE status='pending'") as c:
            stats["pending_requests"] = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM volunteers") as c:
            stats["total_volunteers"] = (await c.fetchone())[0]
        async with db.execute(
            "SELECT COUNT(*) FROM users WHERE DATE(joined_at)=DATE('now')"
        ) as c:
            stats["new_users_today"] = (await c.fetchone())[0]
        return stats
