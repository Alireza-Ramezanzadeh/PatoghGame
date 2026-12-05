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
        "tagline": "سرورهای تاکتیکی ۵v۵ و دث‌مچ ۱۲۸ تیک با پینگ زیر ۳۰ms ایران، آنتی‌چیت فعال و اسکرم‌های شبانه رایگان.",
        "short_meta": "۱۲۸ تیک • پینگ ۲۴ms • اسکرم شبانه رایگان",
        "image": "/static/images/game-cs2.jpg",
        "thumb": "/static/images/thumb-cs2.jpg",
        "specs": [
            {"label": "تیک‌ریت سرور", "value": "128 Tick / Sub-tick"},
            {"label": "دیتاسنتر", "value": "تهران • پینگ زیر ۳۰ms داخلی"},
            {"label": "حالت‌های فعال", "value": "5v5 Competitive • 1v1 Aim • Gather Night"},
            {"label": "آنتی‌چیت", "value": "VAC + Server Match Anti-Cheat"},
        ],
        "steps": [
            "بازی Counter-Strike 2 را از استیم اجرا کنید و Developer Console (~) را باز کنید.",
            "آدرس سرور موردنظر را کپی کرده و دستور connect <IP> را وارد نمایید.",
            "با پینگ داخلی ایران و بدون نیاز به فیلترشکن وارد مچ یا اسکرم شبانه شوید."
        ],
    },
    "minecraft": {
        "slug": "minecraft",
        "title": "ماینکرفت",
        "en_title": "Minecraft",
        "tagline": "سرور سروایول و بدوارز روی هسته محبوب ۱.۲۱.۱ (پشتیبانی کامل از ۱.۲۰.۱ تا ۱.۲۱.۴+ و بدراک) بدون نیاز به اکانت اورجینال.",
        "short_meta": "۱.۲۱.۱ تا ۱.۲۱.۴+ • جاوا و بدراک (رسمی/کرک)",
        "image": "/static/images/game-minecraft.jpg",
        "thumb": "/static/images/game-minecraft.jpg",
        "specs": [
            {"label": "هسته و نسخه‌های پشتیبانی‌شده", "value": "Paper 1.21.1 + ViaVersion (1.20.1 تا 1.21.4+ & Bedrock)"},
            {"label": "نوع اکانت", "value": "رسمی و کرک‌شده (Offline Mode / TLauncher)"},
            {"label": "حالت‌های فعال", "value": "Survival Economy • Bedwars 2v2 / 4v4"},
            {"label": "امنیت و بکاپ", "value": "بکاپ خودکار هر ۶ ساعت + حفاظت زمین (Claim)"},
        ],
        "steps": [
            "ماینکرفت جاوا (ترجیحاً نسخه ۱.۲۱.۱ یا ۱.۲۰.۱ تا ۱.۲۱.۴+) یا بدراک موبایل/ویندوز را اجرا کنید.",
            "در بخش Multiplayer گزینه Add Server را بزنید و آدرس play.patoghgame.ir یا event.patoghgame.ir را وارد کنید.",
            "بدون نیاز به اکانت اورجینال و بدون فیلترشکن وارد دنیای سروایول یا آرنای بدوارز شوید."
        ],
    },
    "generals": {
        "slug": "generals",
        "title": "جنرالز زیرو آور",
        "en_title": "C&C: Generals Zero Hour",
        "tagline": "لابی اختصاصی و بدون لگ جنرالز زیرو آور با پچ ۱.۰۴ و GenTool؛ خداحافظی با قطعی‌های گیم‌رنجر و فیلترشکن.",
        "short_meta": "۱.۰۴ + GenTool • لابی مستقیم بدون گیم‌رنجر",
        "image": "/static/images/game-generals.jpg",
        "thumb": "/static/images/thumb-generals.jpg",
        "specs": [
            {"label": "نسخه استاندارد", "value": "Zero Hour 1.04 + GenPatcher & GenTool"},
            {"label": "حالت‌های بازی", "value": "1v1 KOTH • 2v2 Random Army • 4v4 نوستالژی"},
            {"label": "شبکه اتصال", "value": "لابی مستقیم ایران + Radmin / Direct IP (بدون نیاز به VPN خارجی)"},
            {"label": "آنتی‌چیت و ریپلی", "value": "قفل FPS تورنمنت + بررسی خودکار GenTool"},
        ],
        "steps": [
            "پچ استاندارد Zero Hour 1.04 و ابزار GenPatcher + GenTool را روی سیستم خود فعال داشته باشید.",
            "آدرس لابی پاتوق را کپی کرده یا از بخش Multiplayer > Direct Connect متصل شوید.",
            "برای دریافت پک آماده نصب یا هماهنگی مچ‌های ۱v۱ و ۲v۲ وارد چنل جنرالز پاتوق شوید."
        ],
    },
}

# Cohesive Platform Seed Data
DEFAULT_DATA = {
    "broadcast": "رویدادهای رایگان پاتوق گیم باز شد — ثبت‌نام بدون هزینه برای افتتاحیه فصل ماینکرفت ۱.۲۱.۱، لیگ ۱v۱ کانتر ۲ و کارگاه جنرالز زیرو آور فعال است.",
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
            "version": "128 Tick • 5v5 & Gather Night",
            "image": "/static/images/game-cs2.jpg",
            "thumb": "/static/images/thumb-cs2.jpg",
            "description": "مچ‌های ۵v۵ تاکتیکی و اسکرم شبانه کاپیتان‌ها با آنتی‌چیت فعال، مپ‌پول استاندارد و پینگ داخلی ایران."
        },
        {
            "id": "mc-survival",
            "game_slug": "minecraft",
            "venue_name": "Minecraft Survival",
            "city_zone": "هسته ۱.۲۱.۱ • رسمی و کرک + بدراک",
            "name": "ماینکرفت — سروایول و اکونومی",
            "game": "Minecraft",
            "ip": "play.patoghgame.ir",
            "port": "25565",
            "status": "online",
            "players": 28,
            "max_players": 120,
            "ping": "21ms",
            "badge": "آنلاین",
            "version": "Paper 1.21.1 (1.20.1–1.21.4+ & Bedrock)",
            "image": "/static/images/game-minecraft.jpg",
            "thumb": "/static/images/game-minecraft.jpg",
            "description": "فصل جدید سروایول با هسته محبوب ۱.۲۱.۱، پشتیبانی از نسخه موبایل و کلاینت‌های کرک‌شده، سیستم Claim و ایونت‌های هفتگی."
        },
        {
            "id": "generals-classic",
            "game_slug": "generals",
            "venue_name": "Generals Classic",
            "city_zone": "پچ ۱.۰۴ + GenTool • سرور ایران",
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
            "description": "لابی پایدار ۱v۱ تا ۴v۴ بدون نیاز به گیم‌رنجر، همراه با کارگاه حل خطای ویندوز ۱۱ و هماهنگی مستقیم تیم‌ها."
        },
        {
            "id": "mc-bedwars",
            "game_slug": "minecraft",
            "venue_name": "Bedwars Arena",
            "city_zone": "پشتیبانی ۱.۸.۹ تا ۱.۲۱.۴+ • ۱۴/۳۲ بازیکن",
            "name": "ماینکرفت — بدوارز آرنا",
            "game": "Minecraft Bedwars",
            "ip": "event.patoghgame.ir",
            "port": "25565",
            "status": "online",
            "players": 14,
            "max_players": 32,
            "ping": "18ms",
            "badge": "۱۴/۳۲",
            "version": "1.8.9 – 1.21.4+ • ViaVersion",
            "image": "/static/images/game-minecraft.jpg",
            "thumb": "/static/images/game-minecraft.jpg",
            "description": "آرنای سریع بدوارز با پشتیبانی هم‌زمان از نسخه PvP کلاسیک ۱.۸.۹ تا ۱.۲۱.۴+ برای مچ‌های رفیق‌یاب ۲v۲ و ۴v۴."
        },
        {
            "id": "cs2-warmup",
            "game_slug": "cs2",
            "venue_name": "CS2 Aim & Warmup",
            "city_zone": "Aim 1v1 & Deathmatch • رایگان",
            "name": "کانتر استرایک ۲ — تمرین و لیگ ۱v۱",
            "game": "Counter-Strike 2",
            "ip": "dm.patoghgame.ir",
            "port": "27016",
            "status": "online",
            "players": 16,
            "max_players": 24,
            "ping": "22ms",
            "badge": "آنلاین",
            "version": "1v1 Aim / FFA HS • 128 Tick",
            "image": "/static/images/game-cs2.jpg",
            "thumb": "/static/images/thumb-cs2.jpg",
            "description": "سرور آزاد دث‌مچ و آرنای ۱v۱ Aim برای گرم کردن سریع و برگزاری رقابت‌های هفتگی Aim & AWP King."
        },
        {
            "id": "generals-tourney",
            "game_slug": "generals",
            "venue_name": "Generals Tournament",
            "city_zone": "KOTH & Random Army • آماده",
            "name": "جنرالز — روم تورنمنت و رندوم آرمی",
            "game": "C&C: Generals Zero Hour",
            "ip": "tourney.patoghgame.ir",
            "port": "16001",
            "status": "online",
            "players": 6,
            "max_players": 16,
            "ping": "25ms",
            "badge": "آماده",
            "version": "Competitive 1.04 + GenTool",
            "image": "/static/images/game-generals.jpg",
            "thumb": "/static/images/thumb-generals.jpg",
            "description": "روم رسمی برگزاری مسابقات رایگان King of the Hill و تورنمنت‌های ۲v۲ رندوم‌آرمی با نظارت داور و ثبت ریپلی."
        }
    ],
    "events": [
        {
            "id": "ev-mc-smp-launch",
            "code": "MC-SMP1",
            "game_slug": "minecraft",
            "title": "شب اول بقا — افتتاحیه فصل جدید SMP (۱.۲۱.۱)",
            "day": "۱۴",
            "month": "آذر",
            "tag": "ثبت‌نام رایگان",
            "game": "Minecraft 1.21.1+ / Bedrock",
            "date": "پنج‌شنبه ۱۴ آذر — ساعت ۲۰:۰۰",
            "prize": "نشان «بنیان‌گذار فصل ۱» + رنک ویژه",
            "capacity": 60,
            "registered": 38,
            "status": "active",
            "image": "/static/images/game-minecraft.jpg",
            "description": "شروع هم‌زمان دنیای جدید سروایول روی هسته ۱.۲۱.۱ (بدون نیاز به اکانت اورجینال). همه بازیکنان از نقطه صفر برای ساخت پایگاه و اقتصاد فصل رقابت می‌کنند."
        },
        {
            "id": "ev-cs2-aim-king",
            "code": "CS2-1V1",
            "game_slug": "cs2",
            "title": "لیگ شامگاه ۱v۱ Aim & AWP King",
            "day": "۱۹",
            "month": "آذر",
            "tag": "ثبت‌نام رایگان",
            "game": "Counter-Strike 2",
            "date": "سه‌شنبه ۱۹ آذر — ساعت ۲۱:۳۰",
            "prize": "تگ King of Aim در سایت + اسلات VIP",
            "capacity": 32,
            "registered": 24,
            "status": "active",
            "image": "/static/images/game-cs2.jpg",
            "description": "رقابت تک‌حذفی سریع بدون نیاز به داشتن تیم ۵ نفره؛ روی مپ‌های Aim و AWP با پینگ زیر ۳۰ms مهارت تیراندازی خود را ثابت کنید."
        },
        {
            "id": "ev-generals-koth",
            "code": "GEN-KOTH",
            "game_slug": "generals",
            "title": "شورش ژنرال‌ها — تورنمنت رندوم‌آرمی و KOTH",
            "day": "۲۲",
            "month": "آذر",
            "tag": "ثبت‌نام رایگان",
            "game": "C&C: Generals Zero Hour",
            "date": "جمعه ۲۲ آذر — ساعت ۲۰:۳۰",
            "prize": "تالار فرماندهان جنرالز + نشان قهرمان",
            "capacity": 16,
            "registered": 11,
            "status": "active",
            "image": "/static/images/game-generals.jpg",
            "description": "نبردهای هیجانی با ارتش تصادفی (Random Army) و قوانین استاندارد GenTool 1.04 در نقشه Tournament Desert همراه با پخش زنده فینال."
        },
        {
            "id": "ev-mc-bedwars-buddy",
            "code": "BW-BUDDY",
            "game_slug": "minecraft",
            "title": "بدوارز رفیق‌یاب ۲v۲ و ۴v۴ (تیم‌های تصادفی)",
            "day": "۱۵",
            "month": "آذر",
            "tag": "ثبت‌نام تکی رایگان",
            "game": "Minecraft Bedwars",
            "date": "جمعه ۱۵ آذر — ساعت ۱۹:۳۰",
            "prize": "رنک قهرمان بدوارز + هم‌تیمی دائمی",
            "capacity": 32,
            "registered": 21,
            "status": "active",
            "image": "/static/images/game-minecraft.jpg",
            "description": "بدون نیاز به تیم از پیش‌آماده ثبت‌نام کنید تا در ویس دیسکورد با هم‌تیمی‌های جدید هم‌گروه شوید و برای فتح بیس‌ها بجنگید."
        },
        {
            "id": "ev-cs2-gather",
            "code": "CS2-5V5",
            "game_slug": "cs2",
            "title": "اسکرم شبانه کاپیتان‌ها (۱۰-Man Gather ۵v۵)",
            "day": "۲۱",
            "month": "آذر",
            "tag": "رقابت رایگان ۵v۵",
            "game": "Counter-Strike 2",
            "date": "پنج‌شنبه ۲۱ آذر — ساعت ۲۲:۰۰",
            "prize": "ثبت امتیاز جدول فصل + رول کاپیتان",
            "capacity": 20,
            "registered": 14,
            "status": "active",
            "image": "/static/images/game-cs2.jpg",
            "description": "ده بازیکن وارد لابی می‌شوند، دو کاپیتان یارکشی می‌کنند و مچ کامل رقابتی روی مپ‌های Mirage، Inferno و Ancient برگزار می‌شود."
        },
        {
            "id": "ev-generals-bootcamp",
            "code": "GEN-BOOT",
            "game_slug": "generals",
            "title": "کارگاه نصب GenTool و دست‌گرمی ۴v۴ تازه‌واردها",
            "day": "۲۴",
            "month": "آذر",
            "tag": "آموزش و بازی رایگان",
            "game": "C&C: Generals Zero Hour",
            "date": "یک‌شنبه ۲۴ آذر — ساعت ۲۰:۰۰",
            "prize": "پک آماده Zero Hour 1.04 + ورود به لابی",
            "capacity": 24,
            "registered": 13,
            "status": "active",
            "image": "/static/images/game-generals.jpg",
            "description": "اگر روی ویندوز ۱۰ یا ۱۱ برای اجرای آنلاین جنرالز مشکل دارید، در این سشن رایگان بازی را یک‌جا تنظیم کرده و بلافاصله وارد مچ ۴v۴ می‌شوید."
        }
    ],
    "communities": [
        {
            "id": "com-cs2",
            "name": "دیسکورد کانتر پاتوق",
            "subtitle": "هماهنگی اسکرم ۵v۵ و لیگ ۱v۱",
            "game_slug": "cs2",
            "thumb": "/static/images/thumb-cs2.jpg",
            "url": "https://discord.gg",
            "action_label": "+ عضویت"
        },
        {
            "id": "com-mc",
            "name": "انجمن ماینکرفت ۱.۲۱.۱",
            "subtitle": "کلن‌های SMP، بیلدرها و بدوارز رفیق‌یاب",
            "game_slug": "minecraft",
            "thumb": "/static/images/game-minecraft.jpg",
            "url": "https://discord.gg",
            "action_label": "+ عضویت"
        },
        {
            "id": "com-gen",
            "name": "کامیونیتی جنرالز",
            "subtitle": "پک آماده GenTool، مچ‌میکینگ و ریپلی",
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
            "game": "CS2 Aim King & 5v5 MVP",
            "status": "رتبه اول فصل",
            "avatar": "/static/images/avatar-1.jpg"
        },
        {
            "rank": "02",
            "name": "AriaVoxel",
            "bounty": "۱,۹۲۰ امتیاز",
            "game": "SMP 1.21.1 & Bedwars",
            "status": "بنیان‌گذار برتر",
            "avatar": "/static/images/avatar-2.jpg"
        },
        {
            "rank": "03",
            "name": "General_Sina",
            "bounty": "۱,۶۴۰ امتیاز",
            "game": "Zero Hour KOTH Champion",
            "status": "فرمانده برتر",
            "avatar": "/static/images/avatar-3.jpg"
        }
    ],
    "registrations": [
        {
            "id": "reg-1",
            "event_id": "ev-mc-smp-launch",
            "event_title": "شب اول بقا — افتتاحیه فصل جدید SMP (۱.۲۱.۱)",
            "player_name": "آرش",
            "gamertag": "Arash_MC",
            "discord": "arash_gg#1234",
            "phone": "0912***4567",
            "created_at": "2026-11-24 12:30"
        },
        {
            "id": "reg-2",
            "event_id": "ev-cs2-aim-king",
            "event_title": "لیگ شامگاه ۱v۱ Aim & AWP King",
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
