import os
import json
import uuid
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, Request, HTTPException, Depends, Header
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

app = FastAPI(title="Patogh Game API", version="4.0.0")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data", "store.json")
ADMIN_SECRET = os.getenv("ADMIN_KEY", "patogh2026")

os.makedirs(os.path.join(BASE_DIR, "static"), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "templates"), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "data"), exist_ok=True)

app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# Active Games Catalog (CS2, Minecraft, Generals Zero Hour)
GAMES_CATALOG = {
    "cs2": {
        "slug": "cs2",
        "title": "کانتر استرایک ۲",
        "en_title": "Counter-Strike 2",
        "tagline": "سرورهای تاکتیکی ۵v۵ با تیک‌ریت بالا، آنتی‌چیت فعال و پینگ داخلی ایران.",
        "short_meta": "رقابتی ۵v۵ • پینگ ۲۴ms",
        "image": "/static/images/game-cs2.jpg",
        "thumb": "/static/images/thumb-cs2.jpg",
        "specs": [
            {"label": "تیک‌ریت سرور", "value": "128 Tick / Sub-tick"},
            {"label": "دیتاسنتر", "value": "تهران • پینگ داخلی"},
            {"label": "حالت‌های فعال", "value": "5v5 Competitive • Aim/Warmup"},
            {"label": "آنتی‌چیت", "value": "VAC + Server Match Anti-Cheat"},
        ],
        "steps": [
            "بازی Counter-Strike 2 را از استیم اجرا کنید و Developer Console (~) را باز کنید.",
            "آدرس سرور موردنظر را کپی کرده و دستور connect <IP> را وارد نمایید.",
            "با اتصال مستقیم و پینگ پایین وارد مچ یا تمرین شوید."
        ],
    },
    "minecraft": {
        "slug": "minecraft",
        "title": "ماینکرفت",
        "en_title": "Minecraft",
        "tagline": "سرور سروایول، اکونومی و آرنای بدوارز بدون نیاز به اکانت اورجینال (جاوا و بدراک).",
        "short_meta": "سروایول و بدوارز • بدون نیاز به اکانت رسمی",
        "image": "/static/images/game-minecraft.jpg",
        "thumb": "/static/images/game-minecraft.jpg",
        "specs": [
            {"label": "نسخه‌های پشتیبانی‌شده", "value": "Java 1.20+ & Bedrock"},
            {"label": "نوع اکانت", "value": "رسمی و کرک‌شده (Offline Mode)"},
            {"label": "حالت‌های فعال", "value": "Survival Economy • Bedwars 4v4"},
            {"label": "بکاپ خودکار", "value": "هر ۶ ساعت روی فضای امن"},
        ],
        "steps": [
            "نسخه Java یا Bedrock بازی Minecraft را اجرا کنید و وارد بخش Multiplayer شوید.",
            "گزینه Add Server را بزنید و آدرس play.patoghgame.ir یا event.patoghgame.ir را وارد کنید.",
            "روی سرور کلیک کرده و بدون نیاز به فیلترشکن وارد دنیای بازی شوید."
        ],
    },
    "generals": {
        "slug": "generals",
        "title": "جنرالز زیرو آور",
        "en_title": "C&C: Generals Zero Hour",
        "tagline": "لابی اختصاصی و روم‌های تورنمنت کلاسیک جنرالز با هماهنگی آنلاین و بدون لگ.",
        "short_meta": "لابی کلاسیک و مچ‌میکینگ اختصاصی",
        "image": "/static/images/game-generals.jpg",
        "thumb": "/static/images/thumb-generals.jpg",
        "specs": [
            {"label": "نسخه استاندارد", "value": "Zero Hour 1.04 + GenTool"},
            {"label": "حالت‌های بازی", "value": "1v1 Competitive • 2v2 / 3v3 Team"},
            {"label": "شبکه اتصال", "value": "لابی مستقیم ایران + Radmin / Direct IP"},
            {"label": "آنتی‌لگ", "value": "بهینه‌سازی پکت و قفل FPS تورنمنت"},
        ],
        "steps": [
            "پچ استاندارد Zero Hour 1.04 و ابزار GenTool را روی سیستم خود فعال داشته باشید.",
            "آدرس لابی پاتوق را کپی کرده یا از بخش Multiplayer > Direct Connect متصل شوید.",
            "برای هماهنگی مچ‌های ۱v۱ و ۲v۲ وارد چنل جنرالز در دیسکورد پاتوق شوید."
        ],
    },
}

# Cohesive Platform Seed Data
DEFAULT_DATA = {
    "broadcast": "فصل جدید لیگ‌های پاتوق گیم آغاز شد — ثبت‌نام رایگان برای تورنمنت‌های کانتر ۲، بدوارز ماینکرفت و جنرالز زیرو آور فعال است.",
    "servers": [
        {
            "id": "cs2-competitive",
            "game_slug": "cs2",
            "venue_name": "CS2 Competitive",
            "city_zone": "دیتاسنتر تهران • ۱۲۸ تیک",
            "name": "کانتر استرایک ۲ — رقابتی ۵v۵",
            "game": "Counter-Strike 2",
            "ip": "cs2.patoghgame.ir",
            "port": "27015",
            "status": "online",
            "players": 10,
            "max_players": 10,
            "ping": "24ms",
            "badge": "۱۰/۱۰",
            "version": "128 Tick • Competitive",
            "image": "/static/images/game-cs2.jpg",
            "thumb": "/static/images/thumb-cs2.jpg",
            "description": "رویارویی تاکتیکی ۵v۵ با آنتی‌چیت فعال، مپ‌پول استاندارد تورنمنت و ثبت رکورد فصلی."
        },
        {
            "id": "mc-survival",
            "game_slug": "minecraft",
            "venue_name": "Minecraft Survival",
            "city_zone": "جاوا و بدراک • رسمی و کرک",
            "name": "ماینکرفت — سروایول و اکونومی",
            "game": "Minecraft",
            "ip": "play.patoghgame.ir",
            "port": "25565",
            "status": "online",
            "players": 28,
            "max_players": 120,
            "ping": "21ms",
            "badge": "آنلاین",
            "version": "Java & Bedrock (1.20+)",
            "image": "/static/images/game-minecraft.jpg",
            "thumb": "/static/images/game-minecraft.jpg",
            "description": "ساخت‌وساز آزاد، سیستم حفاظت زمین (Claim)، اقتصاد پویا و ایونت‌های هفتگی با پینگ پایین."
        },
        {
            "id": "generals-classic",
            "game_slug": "generals",
            "venue_name": "Generals Classic",
            "city_zone": "۱v۱ و ۲v۲ • سرور ایران",
            "name": "جنرالز زیرو آور — نبرد کلاسیک",
            "game": "C&C: Generals Zero Hour",
            "ip": "gen.patoghgame.ir",
            "port": "16000",
            "status": "online",
            "players": 12,
            "max_players": 24,
            "ping": "26ms",
            "badge": "۲۶ms",
            "version": "Zero Hour 1.04 • GenTool",
            "image": "/static/images/game-generals.jpg",
            "thumb": "/static/images/thumb-generals.jpg",
            "description": "نبردهای استراتژیک ۱v۱ تا ۳v۳ با اتصال پایدار داخلی، بدون لگ و هماهنگی مستقیم تیم‌ها."
        },
        {
            "id": "mc-bedwars",
            "game_slug": "minecraft",
            "venue_name": "Bedwars Arena",
            "city_zone": "۴ تیمه • ۱۴/۳۲ بازیکن",
            "name": "ماینکرفت — بدوارز آرنا",
            "game": "Minecraft Bedwars",
            "ip": "event.patoghgame.ir",
            "port": "25565",
            "status": "online",
            "players": 14,
            "max_players": 32,
            "ping": "18ms",
            "badge": "۱۴/۳۲",
            "version": "1.8.9 - 1.21 • Low Latency",
            "image": "/static/images/game-minecraft.jpg",
            "thumb": "/static/images/game-minecraft.jpg",
            "description": "آرنای سریع و رقابتی بدوارز برای مچ‌های تیمی و تورنمنت‌های حذفی آخر هفته."
        },
        {
            "id": "cs2-warmup",
            "game_slug": "cs2",
            "venue_name": "CS2 Aim & Warmup",
            "city_zone": "Aim & Deathmatch • رایگان",
            "name": "کانتر استرایک ۲ — تمرین و دث‌مچ",
            "game": "Counter-Strike 2",
            "ip": "dm.patoghgame.ir",
            "port": "27016",
            "status": "online",
            "players": 16,
            "max_players": 24,
            "ping": "22ms",
            "badge": "آنلاین",
            "version": "FFA / HS Only • 128 Tick",
            "image": "/static/images/game-cs2.jpg",
            "thumb": "/static/images/thumb-cs2.jpg",
            "description": "سرور آزاد دث‌مچ برای گرم کردن ایم قبل از مچ‌های رقابتی و تمرین اسلحه."
        },
        {
            "id": "generals-tourney",
            "game_slug": "generals",
            "venue_name": "Generals Tournament",
            "city_zone": "مچ‌میکینگ اختصاصی • آماده",
            "name": "جنرالز — روم تورنمنت",
            "game": "C&C: Generals Zero Hour",
            "ip": "tourney.patoghgame.ir",
            "port": "16001",
            "status": "online",
            "players": 6,
            "max_players": 16,
            "ping": "25ms",
            "badge": "آماده",
            "version": "Competitive Bracket • 1.04",
            "image": "/static/images/game-generals.jpg",
            "thumb": "/static/images/thumb-generals.jpg",
            "description": "روم رسمی برگزاری مسابقات دوره‌ای جنرالز زیرو آور با نظارت داور و ثبت ریپلی."
        }
    ],
    "events": [
        {
            "id": "ev-bedwars-cup",
            "code": "BW-CUP",
            "game_slug": "minecraft",
            "title": "تورنمنت بدوارز پاتوق ۴v۴",
            "day": "۱۴",
            "month": "آذر",
            "tag": "ثبت‌نام باز",
            "game": "Minecraft Bedwars",
            "date": "پنج‌شنبه ۱۴ آذر — ساعت ۲۰:۰۰",
            "prize": "۵۰۰,۰۰۰ تومان + رول ویژه",
            "capacity": 32,
            "registered": 19,
            "status": "active",
            "image": "/static/images/game-minecraft.jpg",
            "description": "چهار راند حذفی تا فینال بزرگ در آرنای بدوارز پاتوق. تیم‌های ۴ نفره برای فتح پایگاه حریف رقابت می‌کنند."
        },
        {
            "id": "ev-cs2-cup",
            "code": "CS2-5V5",
            "game_slug": "cs2",
            "title": "کاپ ۵v۵ کانتر استرایک ۲",
            "day": "۲۱",
            "month": "آذر",
            "tag": "رقابت تیمی",
            "game": "Counter-Strike 2",
            "date": "جمعه ۲۱ آذر — ساعت ۲۱:۰۰",
            "prize": "۱,۰۰۰,۰۰۰ تومان جایزه نقدی",
            "capacity": 16,
            "registered": 12,
            "status": "active",
            "image": "/static/images/game-cs2.jpg",
            "description": "تورنمنت رسمی ۵v۵ روی مپ‌های Mirage، Inferno و Ancient با داوری زنده و آنتی‌چیت اختصاصی."
        },
        {
            "id": "ev-generals-league",
            "code": "GEN-1V1",
            "game_slug": "generals",
            "title": "لیگ جنرالز زیرو آور",
            "day": "۲۸",
            "month": "آذر",
            "tag": "استراتژیک کلاسیک",
            "game": "C&C: Generals Zero Hour",
            "date": "جمعه ۲۸ آذر — ساعت ۲۰:۳۰",
            "prize": "۶۰۰,۰۰۰ تومان + نشان قهرمان",
            "capacity": 16,
            "registered": 9,
            "status": "active",
            "image": "/static/images/game-generals.jpg",
            "description": "رقابت‌های تک‌حذفی ۱v۱ و فینال Best-of-3 در نقشه Tournament Desert با قوانین استاندارد GenTool."
        }
    ],
    "communities": [
        {
            "id": "com-cs2",
            "name": "دیسکورد کانتر پاتوق",
            "subtitle": "هماهنگی ۵v۵ و پیدا کردن هم‌تیمی",
            "game_slug": "cs2",
            "thumb": "/static/images/thumb-cs2.jpg",
            "url": "https://discord.gg",
            "action_label": "+ عضویت"
        },
        {
            "id": "com-mc",
            "name": "انجمن ماینکرفت ایران",
            "subtitle": "کلن‌های سروایول و تیم‌های بدوارز",
            "game_slug": "minecraft",
            "thumb": "/static/images/game-minecraft.jpg",
            "url": "https://discord.gg",
            "action_label": "+ عضویت"
        },
        {
            "id": "com-gen",
            "name": "کامیونیتی جنرالز",
            "subtitle": "چنل مچ‌میکینگ و ارسال ریپلی",
            "game_slug": "generals",
            "thumb": "/static/images/thumb-generals.jpg",
            "url": "https://t.me",
            "action_label": "+ عضویت"
        }
    ],
    "most_wanted": [
        {
            "rank": "01",
            "name": "Arman_Clutch",
            "bounty": "۲,۴۵۰ امتیاز",
            "game": "CS2 Competitive MVP",
            "status": "رتبه اول فصل",
            "avatar": "/static/images/avatar-1.jpg"
        },
        {
            "rank": "02",
            "name": "AriaVoxel",
            "bounty": "۱,۹۲۰ امتیاز",
            "game": "Bedwars Champion",
            "status": "قهرمان بدوارز",
            "avatar": "/static/images/avatar-2.jpg"
        },
        {
            "rank": "03",
            "name": "General_Sina",
            "bounty": "۱,۶۴۰ امتیاز",
            "game": "Zero Hour 1v1 Top",
            "status": "فرمانده برتر",
            "avatar": "/static/images/avatar-3.jpg"
        }
    ],
    "registrations": [
        {
            "id": "reg-1",
            "event_id": "ev-bedwars-cup",
            "event_title": "تورنمنت بدوارز پاتوق ۴v۴",
            "player_name": "آرش",
            "gamertag": "Arash_MC",
            "discord": "arash_gg#1234",
            "phone": "0912***4567",
            "created_at": "2026-11-24 12:30"
        },
        {
            "id": "reg-2",
            "event_id": "ev-cs2-cup",
            "event_title": "کاپ ۵v۵ کانتر استرایک ۲",
            "player_name": "سهراب",
            "gamertag": "Sohrab_CS2",
            "discord": "sohrab_ir",
            "phone": "0935***8899",
            "created_at": "2026-11-24 13:15"
        }
    ]
}


def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                for key in ("most_wanted", "communities", "servers", "events", "registrations", "broadcast"):
                    if key not in data:
                        data[key] = json.loads(json.dumps(DEFAULT_DATA[key]))
                return data
        except Exception:
            pass
    return json.loads(json.dumps(DEFAULT_DATA))


def save_data(data):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Error saving data: {e}")


class RegisterRequest(BaseModel):
    event_id: str
    player_name: str
    gamertag: str
    discord: str
    phone: Optional[str] = ""


class EventCreateRequest(BaseModel):
    title: str
    game: str
    date: str
    prize: str
    capacity: int
    description: str


class BroadcastRequest(BaseModel):
    message: str


class ServerUpdateRequest(BaseModel):
    id: str
    status: str
    players: int
    max_players: int
    ping: str


def verify_admin(admin_key: Optional[str] = Header(None, alias="X-Admin-Key")):
    if admin_key != ADMIN_SECRET:
        raise HTTPException(status_code=401, detail="کد دسترسی مدیریت نامعتبر است.")
    return True


def build_common_context(request: Request, active_nav: str):
    data = load_data()
    servers = data.get("servers", [])
    events = data.get("events", [])
    total_players = sum(s.get("players", 0) for s in servers)
    active_servers_count = sum(1 for s in servers if s.get("status") == "online")
    upcoming_events_count = sum(1 for e in events if e.get("status", "active") == "active")
    return {
        "request": request,
        "active_nav": active_nav,
        "broadcast": data.get("broadcast", ""),
        "servers": servers,
        "events": events,
        "communities": data.get("communities", DEFAULT_DATA["communities"]),
        "most_wanted": data.get("most_wanted", []),
        "games_catalog": GAMES_CATALOG,
        "total_players": total_players,
        "active_servers_count": active_servers_count,
        "upcoming_events_count": upcoming_events_count,
    }


@app.get("/health")
def health_check():
    return {"status": "ok", "theme": "dark_modular_v4", "app": "PatoghGame", "time": datetime.utcnow().isoformat()}


@app.get("/", response_class=HTMLResponse)
def index_page(request: Request):
    ctx = build_common_context(request, active_nav="home")
    return templates.TemplateResponse("index.html", ctx)


@app.get("/servers", response_class=HTMLResponse)
def servers_page(request: Request):
    ctx = build_common_context(request, active_nav="servers")
    return templates.TemplateResponse("servers.html", ctx)


@app.get("/events", response_class=HTMLResponse)
def events_page(request: Request):
    ctx = build_common_context(request, active_nav="events")
    return templates.TemplateResponse("events.html", ctx)


@app.get("/games/{game_slug}", response_class=HTMLResponse)
def game_detail_page(request: Request, game_slug: str):
    game = GAMES_CATALOG.get(game_slug)
    if not game:
        raise HTTPException(status_code=404, detail="صفحه بازی مورد نظر یافت نشد.")
    ctx = build_common_context(request, active_nav="servers")
    ctx["game"] = game
    ctx["game_servers"] = [s for s in ctx["servers"] if s.get("game_slug") == game_slug]
    ctx["game_events"] = [e for e in ctx["events"] if e.get("game_slug") == game_slug]
    return templates.TemplateResponse("game.html", ctx)


@app.get("/admin", response_class=HTMLResponse)
def admin_page(request: Request):
    data = load_data()
    servers = data.get("servers", [])
    total_players = sum(s.get("players", 0) for s in servers)
    return templates.TemplateResponse(
        "admin.html",
        {
            "request": request,
            "active_nav": "admin",
            "broadcast": data.get("broadcast", ""),
            "servers": servers,
            "events": data.get("events", []),
            "registrations": data.get("registrations", []),
            "total_players": total_players,
            "admin_key": ADMIN_SECRET,
        },
    )


@app.get("/api/status")
def get_system_status():
    data = load_data()
    servers = data.get("servers", [])
    events = data.get("events", [])
    total_players = sum(s.get("players", 0) for s in servers)
    active_servers_count = sum(1 for s in servers if s.get("status") == "online")
    upcoming_events_count = sum(1 for e in events if e.get("status", "active") == "active")
    total_registered = len(data.get("registrations", []))
    return {
        "status": "online",
        "platform": "Patogh Game",
        "total_players": total_players,
        "active_servers": active_servers_count,
        "total_events": upcoming_events_count,
        "total_registered": total_registered,
        "servers": servers,
        "broadcast": data.get("broadcast", ""),
    }


@app.get("/api/events")
def get_events():
    data = load_data()
    return data.get("events", [])


@app.post("/api/register")
def register_for_event(req: RegisterRequest):
    data = load_data()
    event = next((e for e in data.get("events", []) if e["id"] == req.event_id), None)
    if not event:
        raise HTTPException(status_code=404, detail="رویداد مورد نظر یافت نشد.")

    if event.get("registered", 0) >= event.get("capacity", 32):
        raise HTTPException(status_code=400, detail="ظرفیت این رویداد تکمیل شده است.")

    new_reg = {
        "id": f"reg-{uuid.uuid4().hex[:6]}",
        "event_id": req.event_id,
        "event_title": event.get("title", ""),
        "player_name": req.player_name,
        "gamertag": req.gamertag,
        "discord": req.discord,
        "phone": req.phone,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }

    event["registered"] = event.get("registered", 0) + 1
    data.setdefault("registrations", []).append(new_reg)
    save_data(data)

    return {
        "success": True,
        "message": f"ثبت‌نام شما در «{event['title']}» تایید شد. اطلاع‌رسانی نهایی در دیسکورد پاتوق انجام می‌شود.",
        "event_registered": event["registered"],
        "event_capacity": event["capacity"],
        "registration": new_reg,
    }


@app.post("/api/admin/broadcast")
def update_broadcast(req: BroadcastRequest, _auth: bool = Depends(verify_admin)):
    data = load_data()
    data["broadcast"] = req.message
    save_data(data)
    return {"success": True, "message": "اطلاعیه بالای پلتفرم به‌روزرسانی شد."}


@app.post("/api/admin/events")
def create_event(req: EventCreateRequest, _auth: bool = Depends(verify_admin)):
    data = load_data()
    game_lower = req.game.lower()
    game_slug = "cs2"
    img = "/static/images/game-cs2.jpg"
    if "minecraft" in game_lower or "ماین" in req.game or "بدوارز" in req.game:
        game_slug = "minecraft"
        img = "/static/images/game-minecraft.jpg"
    elif "general" in game_lower or "جنرال" in req.game:
        game_slug = "generals"
        img = "/static/images/game-generals.jpg"

    new_event = {
        "id": f"ev-{uuid.uuid4().hex[:6]}",
        "code": f"PG-{uuid.uuid4().hex[:4].upper()}",
        "game_slug": game_slug,
        "title": req.title,
        "day": "جدید",
        "month": "رویداد",
        "tag": "ثبت‌نام باز",
        "game": req.game,
        "date": req.date,
        "prize": req.prize,
        "capacity": req.capacity,
        "registered": 0,
        "status": "active",
        "image": img,
        "description": req.description,
    }
    data.setdefault("events", []).append(new_event)
    save_data(data)
    return {"success": True, "event": new_event}


@app.delete("/api/admin/events/{event_id}")
def delete_event(event_id: str, _auth: bool = Depends(verify_admin)):
    data = load_data()
    data["events"] = [e for e in data.get("events", []) if e["id"] != event_id]
    save_data(data)
    return {"success": True, "message": "رویداد با موفقیت حذف شد."}


@app.post("/api/admin/servers")
def update_server(req: ServerUpdateRequest, _auth: bool = Depends(verify_admin)):
    data = load_data()
    server = next((s for s in data.get("servers", []) if s["id"] == req.id), None)
    if not server:
        raise HTTPException(status_code=404, detail="سرور مورد نظر یافت نشد.")
    server["status"] = req.status
    server["players"] = req.players
    server["max_players"] = req.max_players
    server["ping"] = req.ping
    server["badge"] = f"{req.players}/{req.max_players}" if req.status == "online" else "آفلاین"
    save_data(data)
    return {"success": True, "server": server}


@app.get("/api/admin/registrations")
def get_all_registrations(_auth: bool = Depends(verify_admin)):
    data = load_data()
    return data.get("registrations", [])
