import os
import json
import uuid
from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, Request, HTTPException, Depends, Header
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

app = FastAPI(title="PatoghGame — Vice City Edition API", version="3.0.0")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data", "store.json")
ADMIN_SECRET = os.getenv("ADMIN_KEY", "patogh2026")

os.makedirs(os.path.join(BASE_DIR, "static"), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "templates"), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "data"), exist_ok=True)

app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# AAA Vice City Seed Data
DEFAULT_DATA = {
    "broadcast": "📻 رادیو وایس‌سیتی (VICE FM 98.5): مسابقات شبانه پاتوق در بلوار Ocean Drive آغاز شد — ورود برای تمام شهروندان رایگان است.",
    "servers": [
        {
            "id": "mc-malibu",
            "venue_name": "MALIBU CLUB",
            "venue_persian": "کلوب مالیبو",
            "city_zone": "Ocean Beach Strip",
            "district_theme": "malibu",
            "map_x": 84,
            "map_y": 44,
            "name": "سرور ماینکرفت پاتوق (Survival & Economy)",
            "game": "Minecraft 1.20+",
            "game_icon": "⛏️",
            "ip": "play.patoghgame.ir",
            "port": "25565",
            "status": "online",
            "players": 28,
            "max_players": 120,
            "ping": "21ms",
            "version": "Java & Bedrock (رسمی و کرک)",
            "wanted_level": 3,
            "image": "/static/images/malibu-club.jpg",
            "description": "منطقه ساحلی و تفریحی وایس‌سیتی؛ ساخت‌و‌ساز آزاد، اقتصاد پویا، محافظت از زمین‌ها و ایونت‌های شبانه با پینگ پایین."
        },
        {
            "id": "cs2-docks",
            "venue_name": "VICE PORT DOCKS",
            "venue_persian": "اسکله وایس‌پورت",
            "city_zone": "Vice Port Industrial Harbor",
            "district_theme": "docks",
            "map_x": 23,
            "map_y": 82,
            "name": "سرور تاکتیکال ۵v5 کانتر استرایک ۲",
            "game": "Counter-Strike 2",
            "game_icon": "🎯",
            "ip": "cs2.patoghgame.ir",
            "port": "27015",
            "status": "online",
            "players": 10,
            "max_players": 10,
            "ping": "24ms",
            "version": "128 Tickrate • Competitive",
            "wanted_level": 5,
            "image": "/static/images/vice-docks.jpg",
            "description": "اسکله صنعتی و کانتینرهای تاریک نبرد؛ رویارویی تاکتیکی ۵v5 با آنتی‌چیت فعال، رکورد دمو و لیدربرد هفتگی."
        },
        {
            "id": "mc-bedwars-arena",
            "venue_name": "NEON ARENA",
            "venue_persian": "آرنای نئونی",
            "city_zone": "Downtown Vice Plaza",
            "district_theme": "arena",
            "map_x": 49,
            "map_y": 44,
            "name": "میدان مسابقات بدوارز (Bedwars Cup)",
            "game": "Minecraft Bedwars",
            "game_icon": "⚔️",
            "ip": "event.patoghgame.ir",
            "port": "25565",
            "status": "online",
            "players": 14,
            "max_players": 32,
            "ping": "18ms",
            "version": "1.8.9 - 1.20+ • Low Latency",
            "wanted_level": 4,
            "image": "/static/images/neon-arena.jpg",
            "description": "آرنای زیرزمینی مرکز شهر با نورپردازی نئونی؛ تورنمنت‌های حذفی و سریع بدوارز بدون نیاز به اکانت اورجینال."
        }
    ],
    "events": [
        {
            "id": "ev-bedwars-heist",
            "code": "OP-BLACKOUT",
            "title": "سرقت بزرگ بدوارز ۴v4 (Heist of Vice City)",
            "tag": "CLASSIFIED MISSION",
            "game": "Minecraft Bedwars",
            "date": "جمعه ۲ آذر — ساعت ۲۰:۰۰",
            "prize": "۵۰۰,۰۰۰ تومان + رول Kingpin",
            "capacity": 32,
            "registered": 19,
            "status": "active",
            "wanted_level": 5,
            "image": "/static/images/neon-arena.jpg",
            "description": "چهار راند حذفی تا فینال بزرگ در آرنای زیرزمینی شهر. تیم‌های ۴ نفره برای تصاحب الماس و دفاع از پایگاه می‌جنگند."
        },
        {
            "id": "ev-cs2-shootout",
            "code": "OP-TURFWAR",
            "title": "جنگ قلمرو ۵v5 کانتر ۲ (Port Turf War)",
            "tag": "HIGH RISK OPS",
            "game": "Counter-Strike 2",
            "date": "پنج‌شنبه ۸ آذر — ساعت ۲۱:۰۰",
            "prize": "۱,۰۰۰,۰۰۰ تومان جایزه نقدی",
            "capacity": 16,
            "registered": 12,
            "status": "active",
            "wanted_level": 5,
            "image": "/static/images/vice-docks.jpg",
            "description": "نبرد اسکوادهای حرفه‌ای در اسکله وایس‌پورت روی مپ‌های Mirage و Inferno با داوری زنده و آنتی‌چیت اختصاصی."
        },
        {
            "id": "ev-amongus-night",
            "code": "OP-NIGHTFALL",
            "title": "پارتی شبانه امانگ آس (Vice Lounge Night)",
            "tag": "UNDERCOVER",
            "game": "Among Us",
            "date": "سه‌شنبه ۶ آذر — ساعت ۲۱:۳۰",
            "prize": "گیفت کارت + اشتراک Nitro",
            "capacity": 30,
            "registered": 26,
            "status": "active",
            "wanted_level": 2,
            "image": "/static/images/malibu-club.jpg",
            "description": "شناسایی نفوذی‌ها در کلوب مالیبو؛ یک شب دورهمی، خنده و رقابت سالم در چنل ویس دیسکورد پاتوق سیتی."
        }
    ],
    "most_wanted": [
        {
            "rank": "01",
            "name": "Arman_Drifter",
            "bounty": "۲,۴۵۰,۰۰۰ XP",
            "game": "CS2 MVP • Kingpin",
            "status": "EXTREME THREAT",
            "wanted_level": 5,
            "avatar": "/static/images/avatar-1.jpg"
        },
        {
            "rank": "02",
            "name": "ViceVoxel",
            "bounty": "۱,۹۲۰,۰۰۰ XP",
            "game": "Bedwars Champion",
            "status": "HIGH PRIORITY",
            "wanted_level": 4,
            "avatar": "/static/images/avatar-2.jpg"
        },
        {
            "rank": "03",
            "name": "Kiarash_Leonida",
            "bounty": "۱,۵۰۰,۰۰۰ XP",
            "game": "Survival Syndicate",
            "status": "ARMED & ACTIVE",
            "wanted_level": 3,
            "avatar": "/static/images/avatar-3.jpg"
        }
    ],
    "registrations": [
        {
            "id": "reg-1",
            "event_id": "ev-bedwars-heist",
            "event_title": "سرقت بزرگ بدوارز ۴v4 (Heist of Vice City)",
            "player_name": "آرش",
            "gamertag": "Tommy_Vercetti_IR",
            "discord": "arash_gg#1234",
            "phone": "0912***4567",
            "created_at": "2026-11-24 12:30"
        },
        {
            "id": "reg-2",
            "event_id": "ev-bedwars-heist",
            "event_title": "سرقت بزرگ بدوارز ۴v4 (Heist of Vice City)",
            "player_name": "سهراب",
            "gamertag": "Lucia_Vice",
            "discord": "sohrab_vx",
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
                # Ensure new enrichment keys exist if migrating older store.json
                if "most_wanted" not in data:
                    data["most_wanted"] = DEFAULT_DATA["most_wanted"]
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
        raise HTTPException(status_code=401, detail="کد عبور افسر ارشد پاتوق نامعتبر است.")
    return True

@app.get("/health")
def health_check():
    return {"status": "ok", "theme": "gta6_vice_city_aaa", "app": "PatoghGame", "time": datetime.utcnow().isoformat()}

@app.get("/", response_class=HTMLResponse)
def index_page(request: Request):
    data = load_data()
    servers = data.get("servers", [])
    events = data.get("events", [])
    total_players = sum(s.get("players", 0) for s in servers)
    active_servers_count = sum(1 for s in servers if s.get("status") == "online")
    upcoming_events_count = sum(1 for e in events if e.get("status", "active") == "active")
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "broadcast": data.get("broadcast", ""),
            "servers": servers,
            "events": events,
            "most_wanted": data.get("most_wanted", []),
            "total_players": total_players,
            "active_servers_count": active_servers_count,
            "upcoming_events_count": upcoming_events_count
        }
    )

@app.get("/admin", response_class=HTMLResponse)
def admin_page(request: Request):
    data = load_data()
    return templates.TemplateResponse(
        "admin.html",
        {
            "request": request,
            "broadcast": data.get("broadcast", ""),
            "servers": data.get("servers", []),
            "events": data.get("events", []),
            "registrations": data.get("registrations", []),
            "admin_key": ADMIN_SECRET
        }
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
        "city": "Patogh City / Vice Edition",
        "total_players": total_players,
        "active_servers": active_servers_count,
        "total_events": upcoming_events_count,
        "total_registered": total_registered,
        "servers": servers,
        "broadcast": data.get("broadcast", "")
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
        raise HTTPException(status_code=404, detail="قرارداد مورد نظر یافت نشد.")

    if event.get("registered", 0) >= event.get("capacity", 32):
        raise HTTPException(status_code=400, detail="ظرفیت این قرارداد تکمیل شده است.")

    new_reg = {
        "id": f"reg-{uuid.uuid4().hex[:6]}",
        "event_id": req.event_id,
        "event_title": event.get("title", ""),
        "player_name": req.player_name,
        "gamertag": req.gamertag,
        "discord": req.discord,
        "phone": req.phone,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
    }

    event["registered"] = event.get("registered", 0) + 1
    data.setdefault("registrations", []).append(new_reg)
    save_data(data)

    return {
        "success": True,
        "message": f"قرارداد «{event['title']}» با موفقیت پذیرفته شد! جزئیات ماموریت در دیسکورد ارسال می‌شود.",
        "event_registered": event["registered"],
        "event_capacity": event["capacity"],
        "registration": new_reg
    }

@app.post("/api/admin/broadcast")
def update_broadcast(req: BroadcastRequest, _auth: bool = Depends(verify_admin)):
    data = load_data()
    data["broadcast"] = req.message
    save_data(data)
    return {"success": True, "message": "بیسیم پلیس و تیکر شهری به‌روز شد."}

@app.post("/api/admin/events")
def create_event(req: EventCreateRequest, _auth: bool = Depends(verify_admin)):
    data = load_data()
    new_event = {
        "id": f"ev-{uuid.uuid4().hex[:6]}",
        "code": f"OP-{uuid.uuid4().hex[:4].upper()}",
        "title": req.title,
        "tag": "STREET MISSION",
        "game": req.game,
        "date": req.date,
        "prize": req.prize,
        "capacity": req.capacity,
        "registered": 0,
        "status": "active",
        "wanted_level": 4,
        "image": "/static/images/neon-arena.jpg",
        "description": req.description
    }
    data.setdefault("events", []).append(new_event)
    save_data(data)
    return {"success": True, "event": new_event}

@app.delete("/api/admin/events/{event_id}")
def delete_event(event_id: str, _auth: bool = Depends(verify_admin)):
    data = load_data()
    data["events"] = [e for e in data.get("events", []) if e["id"] != event_id]
    save_data(data)
    return {"success": True, "message": "قرارداد رویداد باطل شد."}

@app.post("/api/admin/servers")
def update_server(req: ServerUpdateRequest, _auth: bool = Depends(verify_admin)):
    data = load_data()
    server = next((s for s in data.get("servers", []) if s["id"] == req.id), None)
    if not server:
        raise HTTPException(status_code=404, detail="مکان سرور یافت نشد.")
    server["status"] = req.status
    server["players"] = req.players
    server["max_players"] = req.max_players
    server["ping"] = req.ping
    save_data(data)
    return {"success": True, "server": server}

@app.get("/api/admin/registrations")
def get_all_registrations(_auth: bool = Depends(verify_admin)):
    data = load_data()
    return data.get("registrations", [])
