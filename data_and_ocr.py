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

BADGES = [
    ("first_step", "🌱 First Step of Faith", "Complete your very first Devotion check-in"),
    ("dawn_watchman", "🌅 7-Day Dawn Watchman", "Log 7 days of Bible reading & devotion"),
    ("faithful_scribe", "✍️ 30-Day Faithful Scribe", "Complete 30 days of personal devotion journals"),
    ("notebook_scanner", "📸 Notebook Scribe", "Scan & save a handwritten notebook photo via OCR"),
    ("altar_builder", "🏡 Family Altar Builder", "Complete 5 Family Altar sessions with your household"),
    ("altar_pillar", "🔥 52-Week Altar Pillar", "Complete 52 Family Altar sessions in 2027"),
    ("answered_prayer", "🙌 Testimony Keeper", "Record an Answered Prayer in your Family Altar"),
    ("nt_explorer", "📖 New Testament Explorer", "Log 100+ AM New Testament readings"),
    ("ot_explorer", "📜 Old Testament Explorer", "Log 100+ PM Old Testament readings"),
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

def default_db():
    return {
        "teams": DEFAULT_TEAMS,
        "users": {
            "Pastor & Dad": {
                "pin": "1234",
                "team": "Trias Family",
                "role": "Team Leader",
                "theme": "👑 Royal Sapphire & Gold (Lively 3D)",
                "custom_primary": "#1D4ED8",
                "custom_accent": "#F59E0B",
                "font_size": 17,
                "xp": 0,
                "devotion_days": 0,
                "am_count": 0,
                "pm_count": 0,
                "ocr_scans": 0,
                "badges": [],
                "devotions": [],
            },
            "Julie Ann": {
                "pin": "1234",
                "team": "Trias Family",
                "role": "Team Leader",
                "theme": "🌹 Rose & Terracotta (Warm Family)",
                "custom_primary": "#BE123C",
                "custom_accent": "#D97706",
                "font_size": 17,
                "xp": 0,
                "devotion_days": 0,
                "am_count": 0,
                "pm_count": 0,
                "ocr_scans": 0,
                "badges": [],
                "devotions": [],
            },
            "Althea Sofia": {
                "pin": "1234",
                "team": "Trias Family",
                "role": "Member",
                "theme": "💜 Lavender Grace (Gentle)",
                "custom_primary": "#7C3AED",
                "custom_accent": "#DB2777",
                "font_size": 16,
                "xp": 0,
                "devotion_days": 0,
                "am_count": 0,
                "pm_count": 0,
                "ocr_scans": 0,
                "badges": [],
                "devotions": [],
            },
            "Chaniel Sebastian": {
                "pin": "1234",
                "team": "Trias Family",
                "role": "Member",
                "theme": "🌌 Midnight Neon (RPG Gamer)",
                "custom_primary": "#38BDF8",
                "custom_accent": "#FBBF24",
                "font_size": 16,
                "xp": 0,
                "devotion_days": 0,
                "am_count": 0,
                "pm_count": 0,
                "ocr_scans": 0,
                "badges": [],
                "devotions": [],
            },
            "Amira Cassandra": {
                "pin": "1234",
                "team": "Trias Family",
                "role": "Member",
                "theme": "🌅 Sunrise Coral & Peach (Joyful)",
                "custom_primary": "#EA580C",
                "custom_accent": "#E11D48",
                "font_size": 16,
                "xp": 0,
                "devotion_days": 0,
                "am_count": 0,
                "pm_count": 0,
                "ocr_scans": 0,
                "badges": [],
                "devotions": [],
            },
            "Lolo & Lola": {
                "pin": "1234",
                "team": "Trias Family",
                "role": "Member",
                "theme": "☀️ Warm Honey & Sage (Homey)",
                "custom_primary": "#4D7C5F",
                "custom_accent": "#D97706",
                "font_size": 22,
                "xp": 0,
                "devotion_days": 0,
                "am_count": 0,
                "pm_count": 0,
                "ocr_scans": 0,
                "badges": [],
                "devotions": [],
            },
        },
        "family_altar": {
            "Trias Family": []
        },
    }

FIREBASE_DB_URL = "https://bible-island-quest-2027-default-rtdb.asia-southeast1.firebasedatabase.app"
SSL_CTX = ssl._create_unverified_context()

def load_db():
    try:
        url = f"{FIREBASE_DB_URL.rstrip('/')}/quest_data.json"
        with urllib.request.urlopen(url, timeout=8, context=SSL_CTX) as resp:
            cloud_data = json.loads(resp.read().decode("utf-8"))
        if cloud_data and isinstance(cloud_data, dict):
            base = default_db()
            for k, v in base.items():
                if isinstance(v, dict) and k in cloud_data:
                    base[k].update(cloud_data[k])
                elif k in cloud_data:
                    base[k] = cloud_data[k]
            for u_info in base.get("users", {}).values():
                u_info.setdefault("devotions", [])
                u_info.setdefault("badges", [])
            return base
    except Exception as exc:
        print("FIREBASE LOAD ERROR:", exc)
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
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


def evaluate_user_badges(db, username):
    """Checks all badge conditions and returns True if a NEW badge was unlocked."""
    u = db["users"][username]
    team = u["team"]
    altar_logs = db.get("family_altar", {}).get(team, [])
    has_answered = any(bool(a.get("answered", "").strip()) for a in altar_logs)
    level = (u.get("xp", 0) // 250) + 1

    rules = {
        "first_step": u.get("devotion_days", 0) >= 1,
        "dawn_watchman": u.get("devotion_days", 0) >= 7,
        "faithful_scribe": u.get("devotion_days", 0) >= 30,
        "notebook_scanner": u.get("ocr_scans", 0) >= 1,
        "altar_builder": len(altar_logs) >= 5,
        "altar_pillar": len(altar_logs) >= 52,
        "answered_prayer": has_answered,
        "nt_explorer": u.get("am_count", 0) >= 100,
        "ot_explorer": u.get("pm_count", 0) >= 100,
        "island_champion": level >= 10,
    }

    old_set = set(u.get("badges", []))
    new_unlocked = [bid for bid, ok in rules.items() if ok]
    u["badges"] = new_unlocked
    return len(set(new_unlocked) - old_set) > 0

_OCR_READER = None

def read_notebook_image(uploaded_file):
    """Reads handwritten/printed journal text from an uploaded image file."""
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
        f"  BIBLE ISLAND QUEST 2027 — YEAR-END SPIRITUAL & FAMILY ALTAR SUMMARY",
        f"  Hero: {username}  |  Team/Family: {team}  |  Level {level} ({u.get('xp', 0)} XP)",
        "======================================================================",
        "",
        f"SUMMARY STATS:",
        f"• Total Devotion Days Logged: {u.get('devotion_days', 0)}",
        f"• AM New Testament Readings: {u.get('am_count', 0)}  |  PM Old Testament Readings: {u.get('pm_count', 0)}",
        f"• Notebook Photos Scanned (OCR): {u.get('ocr_scans', 0)}",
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
        f"PART 2: {team.upper()} — FAMILY ALTAR & ANSWERED PRAYERS",
        "----------------------------------------------------------------------",
    ])
    if not altar_logs:
        lines.append("No Family Altar sessions logged yet.")
    else:
        for idx, a in enumerate(altar_logs, 1):
            lines.append(f"#{idx} | {a.get('date')} | Led by: {a.get('leader')}")
            lines.append(f"   Scripture: {a.get('scripture')}")
            lines.append(f"   Prayer Focus: {a.get('prayers')}")
            if a.get("answered"):
                lines.append(f"   🙌 ANSWERED PRAYER: {a.get('answered')}")
            lines.append("")

    return "\n".join(lines)
