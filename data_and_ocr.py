import json
import os
import ssl
import urllib.request
from datetime import datetime, date

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    import easyocr
    HAS_OCR = True
except ImportError:
    HAS_OCR = False

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(APP_DIR, "bible_island_quest_db.json")
BIBLE_FILE = os.path.join(APP_DIR, "g12_bible_plan_365.json")

FIREBASE_DB_URL = "https://bible-island-quest-2027-default-rtdb.asia-southeast1.firebasedatabase.app"
SSL_CTX = ssl._create_unverified_context()

BADGES = [
    ("first_step", "🌱 First Step of Faith", "Complete your very first Devotion check-in"),
    ("dawn_watchman", "🌅 7-Day Dawn Watchman", "Reach a 7-day Devotion Streak"),
    ("faithful_scribe", "✍️ 30-Day Faithful Scribe", "Complete 30 days of personal devotion journals"),
    ("notebook_scanner", "📸 Notebook Scribe", "Scan & save a handwritten notebook photo via OCR"),
    ("intercessor", "🙏 Faithful Intercessor", "Pray for 5+ requests on the Prayer Request Board"),
    ("altar_builder", "🏡 Family Altar Builder", "Complete 5 Family Altar sessions with your household"),
    ("altar_pillar", "🔥 52-Week Altar Pillar", "Complete 52 Family Altar sessions in 2027"),
    ("answered_prayer", "🙌 Testimony Keeper", "Record an Answered Prayer in Family Altar or Prayer Board"),
    ("nt_explorer", "📖 New Testament Explorer", "Log 100+ AM New Testament readings"),
    ("ot_explorer", "📜 Old Testament Explorer", "Log 100+ PM Old Testament readings"),
    ("word_finisher", "🎓 365-Day Word Finisher", "Complete all 365 AM & 365 PM Bible readings in 2027"),
    ("island_champion", "👑 Bible Island Champion", "Reach Level 10 (2,500+ XP) in 2027"),
]

DEFAULT_TEAMS = [
    "Trias Family",
    "RCC Core Leaders",
    "Men's Cell 1",
    "Women's Cell 1",
    "Youth & Teens Cell",
    "Senior Saints (Lolo & Lola)",
]

def load_bible_plan():
    if os.path.exists(BIBLE_FILE):
        try:
            with open(BIBLE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []

def get_reading_day(plan_list, day_num):
    d = max(1, min(365, int(day_num)))
    if plan_list:
        item = plan_list[(d - 1) % len(plan_list)]
        return item["day"], item["month_day"], item["am"], item["pm"]
    return d, f"Day {d}", "Matthew 1", "Genesis 1–3"

def _new_user_template(team, role, theme, pri, acc, font_size):
    return {
        "pin": "1234",
        "team": team,
        "role": role,
        "theme": theme,
        "custom_primary": pri,
        "custom_accent": acc,
        "font_size": font_size,
        "xp": 0,
        "devotion_days": 0,
        "streak": 0,
        "last_checkin_date": "",
        "grace_month": "",
        "am_count": 0,
        "pm_count": 0,
        "ocr_scans": 0,
        "prayers_offered": 0,
        "badges": [],
        "devotions": [],
    }

def default_db():
    return {
        "teams": DEFAULT_TEAMS,
        "users": {
            "Pastor & Dad": _new_user_template("Trias Family", "Team Leader", "👑 Royal Sapphire & Gold (Lively 3D)", "#1D4ED8", "#F59E0B", 17),
            "Julie Ann": _new_user_template("Trias Family", "Team Leader", "🌹 Rose & Terracotta (Warm Family)", "#BE123C", "#D97706", 17),
            "Althea Sofia": _new_user_template("Trias Family", "Member", "💜 Lavender Grace (Gentle)", "#7C3AED", "#DB2777", 16),
            "Chaniel Sebastian": _new_user_template("Trias Family", "Member", "🌌 Midnight Neon (RPG Gamer)", "#38BDF8", "#FBBF24", 16),
            "Amira Cassandra": _new_user_template("Trias Family", "Member", "🌅 Sunrise Coral & Peach (Joyful)", "#EA580C", "#E11D48", 16),
            "Lolo & Lola": _new_user_template("Trias Family", "Member", "☀️ Warm Honey & Sage (Homey)", "#4D7C5F", "#D97706", 22),
        },
        "family_altar": {
            "Trias Family": []
        },
        "prayer_board": [],
    }

def _normalize_db(raw):
    base = default_db()
    if not raw or not isinstance(raw, dict):
        return base
    if "teams" in raw and isinstance(raw["teams"], list):
        base["teams"] = raw["teams"]
    if "users" in raw and isinstance(raw["users"], dict):
        for uname, uinfo in raw["users"].items():
            if isinstance(uinfo, dict):
                uinfo.setdefault("pin", "1234")
                uinfo.setdefault("streak", 0)
                uinfo.setdefault("last_checkin_date", "")
                uinfo.setdefault("grace_month", "")
                uinfo.setdefault("prayers_offered", 0)
                uinfo.setdefault("devotions", [])
                uinfo.setdefault("badges", [])
                base["users"][uname] = uinfo
    if "family_altar" in raw and isinstance(raw["family_altar"], dict):
        base["family_altar"] = raw["family_altar"]
    if "prayer_board" in raw and isinstance(raw["prayer_board"], list):
        base["prayer_board"] = raw["prayer_board"]
    return base
def load_db():
    try:
        url = f"{FIREBASE_DB_URL.rstrip('/')}/quest_data.json"
        with urllib.request.urlopen(url, timeout=8, context=SSL_CTX) as resp:
            cloud_data = json.loads(resp.read().decode("utf-8"))
        if cloud_data and isinstance(cloud_data, dict):
            return _normalize_db(cloud_data)
    except Exception as exc:
        print("FIREBASE LOAD ERROR:", exc)

    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                return _normalize_db(json.load(f))
        except Exception:
            pass
    db = default_db()
    save_db(db)
    return db

def _sanitize_firebase_keys(obj):
    if isinstance(obj, dict):
        clean = {}
        for k, v in obj.items():
            safe_k = str(k)
            for ch in ("/", ".", "#", "$", "[", "]"):
                safe_k = safe_k.replace(ch, "-")
            clean[safe_k] = _sanitize_firebase_keys(v)
        return clean
    if isinstance(obj, list):
        return [_sanitize_firebase_keys(i) for i in obj]
    return obj

def save_db(db):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2, ensure_ascii=False)
    try:
        url = f"{FIREBASE_DB_URL.rstrip('/')}/quest_data.json"
        payload = json.dumps(_sanitize_firebase_keys(db), ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(url, data=payload, method="PUT")
        req.add_header("Content-Type", "application/json")
        with urllib.request.urlopen(req, timeout=8, context=SSL_CTX) as resp:
            return True, f"Cloud Synced ({resp.status})"
    except Exception as exc:
        print("FIREBASE SAVE ERROR:", exc)
        return False, str(exc)

def update_user_streak(u, today_obj=None):
    """Updates consecutive daily streak with 1 automatic Monthly Grace Pass."""
    today_dt = today_obj or date.today()
    today_str = str(today_dt)
    last_str = u.get("last_checkin_date", "")
    cur_month = today_dt.strftime("%Y-%m")

    if last_str == today_str:
        if u.get("streak", 0) < 1:
            u["streak"] = 1
        return "same_day"

    u["devotion_days"] = u.get("devotion_days", 0) + 1
    u["last_checkin_date"] = today_str

    if not last_str:
        u["streak"] = 1
        return "started"

    try:
        last_dt = datetime.strptime(last_str, "%Y-%m-%d").date()
        gap = (today_dt - last_dt).days
        if gap == 1:
            u["streak"] = u.get("streak", 0) + 1
            return "continued"
        elif gap == 2 and u.get("grace_month", "") != cur_month:
            u["grace_month"] = cur_month
            u["streak"] = u.get("streak", 0) + 1
            return "grace_used"
        else:
            u["streak"] = 1
            return "restarted"
    except Exception:
        u["streak"] = 1
        return "started"

def evaluate_user_badges(db, username):
    u = db["users"][username]
    team = u["team"]
    altar_logs = db.get("family_altar", {}).get(team, [])
    board = db.get("prayer_board", [])
    has_answered = any(bool(a.get("answered", "").strip()) for a in altar_logs) or any(
        p.get("author") == username and p.get("status") == "Answered" for p in board
    )
    level = (u.get("xp", 0) // 250) + 1

    rules = {
        "first_step": u.get("devotion_days", 0) >= 1,
        "dawn_watchman": max(u.get("streak", 0), u.get("devotion_days", 0)) >= 7,
        "faithful_scribe": u.get("devotion_days", 0) >= 30,
        "notebook_scanner": u.get("ocr_scans", 0) >= 1,
        "intercessor": u.get("prayers_offered", 0) >= 5,
        "altar_builder": len(altar_logs) >= 5,
        "altar_pillar": len(altar_logs) >= 52,
        "answered_prayer": has_answered,
        "nt_explorer": u.get("am_count", 0) >= 100,
        "ot_explorer": u.get("pm_count", 0) >= 100,
        "word_finisher": u.get("am_count", 0) >= 365 and u.get("pm_count", 0) >= 365,
        "island_champion": level >= 10,
    }

    old_set = set(u.get("badges", []))
    new_unlocked = [bid for bid, ok in rules.items() if ok]
    u["badges"] = new_unlocked
    return len(set(new_unlocked) - old_set) > 0

def reset_quest_for_new_year(db):
    """Clears all test XP, devotions, altars & prayers while keeping user profiles, PINs & themes."""
    for u in db.get("users", {}).values():
        u["xp"] = 0
        u["devotion_days"] = 0
        u["streak"] = 0
        u["last_checkin_date"] = ""
        u["grace_month"] = ""
        u["am_count"] = 0
        u["pm_count"] = 0
        u["ocr_scans"] = 0
        u["prayers_offered"] = 0
        u["badges"] = []
        u["devotions"] = []
    db["family_altar"] = {t: [] for t in db.get("teams", [])}
    db["prayer_board"] = []
    save_db(db)

_OCR_READER = None

def read_notebook_image(uploaded_file):
    if not HAS_PIL:
        return False, "Pillow is not installed. Run: pip install pillow easyocr"
    if not HAS_OCR:
        return False, "EasyOCR is not installed yet. Run: pip install easyocr (or type your notes below)."
    try:
        global _OCR_READER
        if _OCR_READER is None:
            _OCR_READER = easyocr.Reader(["en"], gpu=False)
        img = Image.open(uploaded_file).convert("RGB")
        import numpy as np
        results = _OCR_READER.readtext(np.array(img), detail=0)
        extracted = "\n".join(results).strip()
        if not extracted:
            return True, "(No clear text detected — please ensure bright lighting and try again, or type manually.)"
        return True, extracted
    except Exception as exc:
        return False, f"OCR read error: {exc}"

def build_year_end_summary(db, username):
    u = db["users"][username]
    team = u["team"]
    altar_logs = db.get("family_altar", {}).get(team, [])
    level = (u.get("xp", 0) // 250) + 1

    lines = [
        "======================================================================",
        "  BIBLE ISLAND QUEST 2027 — YEAR-END SPIRITUAL & FAMILY ALTAR SUMMARY",
        f"  Hero: {username}  |  Team/Family: {team}  |  Level {level} ({u.get('xp', 0)} XP)",
        "======================================================================",
        "",
        "SUMMARY STATS:",
        f"• Total Devotion Days Logged: {u.get('devotion_days', 0)}  |  Consecutive Streak: {u.get('streak', 0)} days",
        f"• AM New Testament Readings: {u.get('am_count', 0)}  |  PM Old Testament Readings: {u.get('pm_count', 0)}",
        f"• Notebook Photos Scanned (OCR): {u.get('ocr_scans', 0)}  |  Prayers Offered: {u.get('prayers_offered', 0)}",
        f"• Family Altar Sessions ({team}): {len(altar_logs)}",
        f"• Badges Unlocked: {len(u.get('badges', []))} / {len(BADGES)}",
        "",
        "----------------------------------------------------------------------",
        "PART 1: PERSONAL DEVOTION & RHEMA JOURNAL",
        "----------------------------------------------------------------------",
    ]
    if not u.get("devotions"):
        lines.append("No personal devotion entries logged yet.")
    else:
        for idx, d in enumerate(u["devotions"], 1):
            session_tag = d.get("session", "AM & PM")
            passage = d.get("passage") or f"AM: {d.get('am_passage', '')} | PM: {d.get('pm_passage', '')}"
            lines.append(f"#{idx} | {d.get('date')} ({d.get('plan_day')}) [{session_tag}]")
            lines.append(f"   Scripture: {passage}")
            if d.get("verse"):
                lines.append(f"   Rhema Verse: {d.get('verse')}")
            lines.append(f"   Reflection: {d.get('reflection')}")
            lines.append("")

    lines.extend([
        "----------------------------------------------------------------------",
        f"PART 2: {team.upper()} — FAMILY ALTAR & HEART CHECK-INS",
        "----------------------------------------------------------------------",
    ])
    if not altar_logs:
        lines.append("No Family Altar sessions logged yet.")
    else:
        for idx, a in enumerate(altar_logs, 1):
            lines.append(f"#{idx} | {a.get('date')} | Led by: {a.get('leader')}")
            lines.append(f"   Scripture: {a.get('scripture')}")
            if a.get("happy"):
                lines.append(f"   😊 Made Us Happy: {a.get('happy')}")
            if a.get("sad"):
                lines.append(f"   😢 Made Us Sad: {a.get('sad')}")
            lines.append(f"   🙏 Prayer Focus: {a.get('prayers')}")
            if a.get("answered"):
                lines.append(f"   🙌 ANSWERED PRAYER: {a.get('answered')}")
            lines.append("")

    return "\n".join(lines)