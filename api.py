from aiohttp import web
import aiosqlite
import os
import logging

DB_PATH = "/tmp/ecoulash.db" if os.path.exists("/tmp") else "ecoulash.db"
logger = logging.getLogger(__name__)
routes = web.RouteTableDef()

CORS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
}


def cors(data, status=200):
    return web.json_response(data, headers=CORS, status=status)


@routes.options("/{path_info:.*}")
async def preflight(request):
    return web.Response(headers=CORS)


# ── SERVE INDEX.HTML ──────────────────────────────────────────────────────────
@routes.get("/")
async def serve_index(request):
    try:
        with open("index.html", "r", encoding="utf-8") as f:
            content = f.read()
        return web.Response(text=content, content_type="text/html")
    except FileNotFoundError:
        return web.Response(text="<h1>404 - index.html topilmadi</h1>", status=404)
    except Exception as e:
        logger.error(f"Error serving index.html: {e}")
        return web.Response(text="<h1>500 - Server xatosi</h1>", status=500)


# ── GET USER ─────────────────────────────────────────────────────────────────
@routes.get("/api/user/{user_id}")
async def get_user(request):
    uid = request.match_info["user_id"]
    if not uid.isdigit():
        return cors({"ok": False, "error": "Noto'g'ri ID"}, 400)
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM users WHERE user_id=?", (int(uid),)) as cur:
                row = await cur.fetchone()
        if not row:
            return cors({"ok": False, "error": "Topilmadi"}, 404)
        return cors({"ok": True, "user": {
            "id":         row["user_id"],
            "full_name":  row["full_name"] or "",
            "phone":      row["phone"] or "",
            "birth_date": row["birth_date"] or "",
            "age":        row["age"] or "",
            "joined":     str(row["joined_at"] or "")[:10],
            "photo_id":   row["photo_id"] or "",
        }})
    except Exception as e:
        logger.error(e)
        return cors({"ok": False, "error": "Server xatosi"}, 500)


# ── GET ITEMS ─────────────────────────────────────────────────────────────────
@routes.get("/api/items")
async def get_items(request):
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM donations WHERE status='pending' ORDER BY created_at DESC LIMIT 50"
            ) as cur:
                rows = await cur.fetchall()
        items = [{"id": r["id"], "item_name": r["item_name"],
                  "quantity": r["quantity"], "description": r["description"] or "",
                  "created_at": str(r["created_at"] or "")[:10]} for r in rows]
        return cors({"ok": True, "items": items})
    except Exception as e:
        return cors({"ok": False, "error": str(e)}, 500)


# ── POST DONATE ───────────────────────────────────────────────────────────────
@routes.post("/api/donate")
async def post_donate(request):
    try:
        body = await request.json()
        uid  = body.get("user_id")
        item = body.get("item_name", "").strip()
        qty  = int(body.get("quantity", 1))
        desc = body.get("description", "")
        if not uid or not item:
            return cors({"ok": False, "error": "Majburiy maydonlar to'ldirilmagan"}, 400)
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute(
                "INSERT INTO donations (donor_id,item_name,quantity,description) VALUES (?,?,?,?)",
                (uid, item, qty, desc)
            )
            await db.commit()
        return cors({"ok": True})
    except Exception as e:
        return cors({"ok": False, "error": str(e)}, 500)


# ── POST REQUEST ──────────────────────────────────────────────────────────────
@routes.post("/api/request")
async def post_request(request):
    try:
        body = await request.json()
        uid  = body.get("user_id")
        item = body.get("item_name", "").strip()
        qty  = int(body.get("quantity", 1))
        desc = body.get("description", "")
        if not uid or not item:
            return cors({"ok": False, "error": "Majburiy maydonlar to'ldirilmagan"}, 400)
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute(
                "INSERT INTO requests (user_id,item_name,quantity,description) VALUES (?,?,?,?)",
                (uid, item, qty, desc)
            )
            await db.commit()
        return cors({"ok": True})
    except Exception as e:
        return cors({"ok": False, "error": str(e)}, 500)


# ── POST VOLUNTEER ────────────────────────────────────────────────────────────
@routes.post("/api/volunteer")
async def post_volunteer(request):
    try:
        body = await request.json()
        uid    = body.get("user_id")
        skills = body.get("skills", "").strip()
        avail  = body.get("availability", "").strip()
        if not uid or not skills:
            return cors({"ok": False, "error": "Majburiy maydonlar to'ldirilmagan"}, 400)
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute(
                "INSERT OR REPLACE INTO volunteers (user_id,skills,availability) VALUES (?,?,?)",
                (uid, skills, avail)
            )
            await db.commit()
        return cors({"ok": True})
    except Exception as e:
        return cors({"ok": False, "error": str(e)}, 500)


# ── ADMIN STATS ───────────────────────────────────────────────────────────────
@routes.get("/api/admin/stats")
async def admin_stats(request):
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute("SELECT COUNT(*) FROM users WHERE is_active=1") as c:
                tu = (await c.fetchone())[0]
            async with db.execute("SELECT COUNT(*) FROM donations") as c:
                td = (await c.fetchone())[0]
            async with db.execute("SELECT COUNT(*) FROM requests") as c:
                tr = (await c.fetchone())[0]
            async with db.execute("SELECT COUNT(*) FROM volunteers") as c:
                tv = (await c.fetchone())[0]
        return cors({"ok": True, "total_users": tu, "total_donations": td,
                     "total_requests": tr, "total_volunteers": tv})
    except Exception as e:
        return cors({"ok": False, "error": str(e)}, 500)


# ── ADMIN USERS ───────────────────────────────────────────────────────────────
@routes.get("/api/admin/users")
async def admin_users(request):
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT user_id,full_name,phone,age,joined_at FROM users WHERE is_active=1 ORDER BY joined_at DESC LIMIT 100"
            ) as cur:
                rows = await cur.fetchall()
        users = [{"user_id": r["user_id"], "full_name": r["full_name"] or "",
                  "phone": r["phone"] or "", "age": r["age"] or "",
                  "joined_at": str(r["joined_at"] or "")[:10]} for r in rows]
        return cors({"ok": True, "users": users})
    except Exception as e:
        return cors({"ok": False, "error": str(e)}, 500)


# ── HEALTH ────────────────────────────────────────────────────────────────────
@routes.get("/health")
async def health(request):
    return cors({"status": "ok"})


async def start_api_server():
    app = web.Application()
    app.add_routes(routes)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.getenv("PORT", "8080"))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    logger.info("API server port {}".format(port))
