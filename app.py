import os
import base64
import streamlit as st
from PIL import Image
from datetime import datetime, date
from ui_theme_audio import THEMES, apply_3d_theme, inject_audio_engine
from data_and_ocr import (
    BADGES, load_bible_plan, get_reading_day,
    load_db, save_db, update_user_streak, evaluate_user_badges,
    reset_quest_for_new_year, read_notebook_image, build_year_end_summary
)

ICON_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app_icon.png")
PAGE_ICON = Image.open(ICON_PATH) if os.path.exists(ICON_PATH) else "🏝️"

st.set_page_config(
    page_title="Bible Island Quest 2027",
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject Mobile Home-Screen App Icon (iOS/Android Shortcut Support)
if os.path.exists(ICON_PATH):
    with open(ICON_PATH, "rb") as _ic_f:
        _b64_icon = base64.b64encode(_ic_f.read()).decode("utf-8")
    st.markdown(
        f'<link rel="apple-touch-icon" href="data:image/png;base64,{_b64_icon}">'
        f'<link rel="icon" type="image/png" href="data:image/png;base64,{_b64_icon}">',
        unsafe_allow_html=True,
    )

db = load_db()
bible_plan = load_bible_plan()

for _k, _def in [
    ("victory_trigger", False),
    ("reading_day", datetime.now().timetuple().tm_yday),
    ("am_ocr_text", ""),
    ("pm_ocr_text", ""),
    ("unlocked_profiles", set()),
]:
    if _k not in st.session_state:
        st.session_state[_k] = _def

# ==============================================================================
# SIDEBAR: PROFILE, PIN, THEME, TEXT SIZE, MELODIC BGM & PASTOR RESET
# ==============================================================================
with st.sidebar:
    if os.path.exists(ICON_PATH):
        st.image(PAGE_ICON, width=76)
    st.markdown("## 🏝️ Bible Island Quest")
    st.caption("RCC Island Park • Family & Cell Devotion Quest")

    user_list = list(db["users"].keys())
    selected_user = st.selectbox("👤 Select Hero / Member:", user_list)

    with st.expander("➕ New Member / Family Sign-Up"):
        new_name = st.text_input("Name / Nickname:")
        new_team = st.selectbox("Join Team / Family:", db["teams"] + ["+ Create New Team"])
        custom_team_name = ""
        if new_team == "+ Create New Team":
            custom_team_name = st.text_input("New Team / Family Name:")
        new_role = st.radio("Role:", ["Member", "Team Leader"], horizontal=True)
        new_pin = st.text_input("Create 4-Digit PIN:", max_chars=4, type="password", placeholder="e.g., 2027")
        if st.button("🚀 Join Quest"):
            clean_name = new_name.strip()
            clean_pin = new_pin.strip()
            final_team = custom_team_name.strip() if new_team == "+ Create New Team" else new_team
            if not clean_name or not final_team:
                st.warning("Please enter your name and select a team.")
            elif not (clean_pin.isdigit() and len(clean_pin) == 4):
                st.warning("Please enter a valid 4-digit numeric PIN (e.g., 2027).")
            else:
                if final_team not in db["teams"]:
                    db["teams"].append(final_team)
                if final_team not in db["family_altar"]:
                    db["family_altar"][final_team] = []
                db["users"][clean_name] = {
                    "pin": clean_pin,
                    "team": final_team,
                    "role": new_role,
                    "theme": "👑 Royal Sapphire & Gold (Lively 3D)",
                    "custom_primary": "#1D4ED8",
                    "custom_accent": "#F59E0B",
                    "font_size": 17,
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
                save_db(db)
                st.success(f"Welcome {clean_name}! Remember your PIN: {clean_pin}")
                st.rerun()

    u = db["users"][selected_user]
    st.markdown(f"**Team:** `{u['team']}`  |  **Role:** `{u['role']}`")

    with st.expander("🔑 Change My 4-Digit PIN"):
        cur_p = st.text_input("Current PIN:", max_chars=4, type="password", key="cur_pin_in")
        nxt_p = st.text_input("New 4-Digit PIN:", max_chars=4, type="password", key="nxt_pin_in")
        if st.button("Update PIN"):
            saved_pin = str(u.get("pin", "1234"))
            if cur_p != saved_pin:
                st.error("Incorrect current PIN.")
            elif not (nxt_p.isdigit() and len(nxt_p) == 4):
                st.warning("New PIN must be exactly 4 digits.")
            else:
                u["pin"] = nxt_p
                save_db(db)
                st.success("PIN updated successfully!")
    st.divider()

    # Personal Theme & Custom Colors
    st.markdown("### 🎨 My Personal Theme")
    theme_names = list(THEMES.keys())
    cur_idx = theme_names.index(u["theme"]) if u.get("theme") in theme_names else 0
    chosen_theme = st.selectbox("Choose Palette:", theme_names, index=cur_idx)
    theme_cfg = dict(THEMES[chosen_theme])

    if st.checkbox("🖌️ Customize My Own Accent Colors", value=False):
        c1, c2 = st.columns(2)
        p_col = c1.color_picker("Primary", u.get("custom_primary", theme_cfg["primary"]))
        a_col = c2.color_picker("Accent", u.get("custom_accent", theme_cfg["accent"]))
        theme_cfg["primary"] = p_col
        theme_cfg["accent"] = a_col
        u["custom_primary"] = p_col
        u["custom_accent"] = a_col

    if chosen_theme != u.get("theme"):
        u["theme"] = chosen_theme
        save_db(db)

    # Grandma & Grandpa Friendly Text Size Slider
    st.markdown("### 🔍 Text Size (Lolo & Lola Friendly)")
    font_px = st.slider("Adjust Reading Size (px):", min_value=14, max_value=26, value=int(u.get("font_size", 17)))
    if font_px != u.get("font_size"):
        u["font_size"] = font_px
        save_db(db)

    # Upgraded Melodic BGM & Sound Effects
    st.markdown("### 🎵 Worship BGM & Sound Effects")
    bgm_style = st.selectbox(
        "Reading Background Music:",
        ["🔇 Muted", "🎹 Worship Piano Arpeggio", "✨ Music Box Lullaby"],
        index=0
    )
    custom_mp3 = st.file_uploader("Or play your own MP3:", type=["mp3", "wav"])
    if custom_mp3 is not None:
        st.audio(custom_mp3, format="audio/mp3", loop=True)
    sfx_on = st.toggle("🔔 Click & Badge Victory Fanfare", value=True)

    # Pastor / Team Leader New Year Reset Tool
    if u.get("role") == "Team Leader":
        st.divider()
        with st.expander("🔄 Pastor's Jan 1, 2027 Reset"):
            st.caption("Clears all test XP, devotions, altars & prayers while keeping all member profiles, PINs & themes.")
            reset_pin_in = st.text_input("Confirm Leader PIN:", type="password", max_chars=4, key="reset_pin_box")
            if st.button("🧹 Reset Test Data for 2027"):
                if reset_pin_in == str(u.get("pin", "1234")):
                    reset_quest_for_new_year(db)
                    st.success("All test stats reset to 0 XP! Ready for Jan 1, 2027!")
                    st.rerun()
                else:
                    st.error("Incorrect Leader PIN.")

apply_3d_theme(theme_cfg, font_px)
inject_audio_engine(bgm_style, sfx_on, play_victory=st.session_state["victory_trigger"])
st.session_state["victory_trigger"] = False

# ==============================================================================
# 4-DIGIT PROFILE PIN LOCK SCREEN
# ==============================================================================
expected_pin = str(u.get("pin", "1234"))
if selected_user not in st.session_state["unlocked_profiles"]:
    st.markdown(f"""
    <div class="card-3d" style="max-width: 480px; margin: 40px auto; text-align: center;">
        <h2>🔒 Profile Locked: {selected_user}</h2>
        <p>Enter your <b>4-digit PIN</b> to access your Devotion & Family Altar Quest.</p>
        <p style="font-size: 0.85em; opacity: 0.75;">(Default PIN for pre-loaded family accounts is <b>1234</b>)</p>
    </div>
    """, unsafe_allow_html=True)

    _, c_pin, _ = st.columns([1, 1.2, 1])
    with c_pin:
        entered_pin = st.text_input("4-Digit PIN:", max_chars=4, type="password", key=f"pin_gate_{selected_user}")
        if st.button("🔓 Unlock My Quest", use_container_width=True):
            if entered_pin == expected_pin:
                st.session_state["unlocked_profiles"].add(selected_user)
                st.rerun()
            else:
                st.error("❌ Incorrect PIN. Please try again.")
    st.stop()

# ==============================================================================
# TOP 3D HERO BANNER & STREAK STATUS
# ==============================================================================
xp = u.get("xp", 0)
level = (xp // 250) + 1
xp_in_lvl = xp % 250
cur_month_str = date.today().strftime("%Y-%m")
grace_avail = "🛡️ Monthly Grace Pass Ready" if u.get("grace_month") != cur_month_str else "⏳ Grace Pass Used This Month"

st.markdown(f"""
<div class="card-3d">
    <h1>🏝️ BIBLE ISLAND QUEST 2027</h1>
    <p>Welcome back, <b>{selected_user}</b> ({u['team']} • {u['role']}) &nbsp;|&nbsp;
    <b>Level {level}</b> &nbsp;|&nbsp; <b>{xp:,} XP</b> &nbsp;|&nbsp;
    🔥 <b>{u.get('streak', 0)}-Day Streak</b> ({u.get('devotion_days', 0)} Total Days) &nbsp;|&nbsp;
    🏆 <b>{len(u.get('badges', []))} / {len(BADGES)} Badges</b> &nbsp;|&nbsp;
    <i>{grace_avail}</i></p>
</div>
""", unsafe_allow_html=True)
st.progress(xp_in_lvl / 250.0, text=f"Level {level} Progress: {xp_in_lvl} / 250 XP to Level {level + 1}")
# ==============================================================================
# MAIN NAVIGATION TABS (7 TABS)
# ==============================================================================
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "📖 Daily Devotion & OCR",
    "🏡 Family Altar",
    "🙏 Prayer Request Board",
    "🏆 Badges & Trophies",
    "👥 Team Leader Board",
    "🏅 Church Leaderboard",
    "📜 2027 Year-End Summary"
])

# ------------------------------------------------------------------------------
# TAB 1: DAILY G12 AM/PM DEVOTION + OCR SCANNER + PAST REFLECTIONS EDITOR
# ------------------------------------------------------------------------------
with tab1:
    nav1, nav2, nav3, nav4 = st.columns([1, 1, 1, 3])
    if nav1.button("◀ Prev Day"):
        st.session_state["reading_day"] = 365 if st.session_state["reading_day"] <= 1 else st.session_state["reading_day"] - 1
        st.rerun()
    if nav2.button("📅 Today"):
        st.session_state["reading_day"] = datetime.now().timetuple().tm_yday
        st.rerun()
    if nav3.button("Next Day ▶"):
        st.session_state["reading_day"] = 1 if st.session_state["reading_day"] >= 365 else st.session_state["reading_day"] + 1
        st.rerun()

    day_id, m_day, am_nt, pm_ot = get_reading_day(bible_plan, st.session_state["reading_day"])
    nav4.markdown(f"### 📅 G12 Reading Guide — Day {day_id} ({m_day})")

    col_am, col_pm = st.columns(2)

    # LEFT COLUMN: MORNING (AM) — NEW TESTAMENT
    with col_am:
        st.markdown(f"""
        <div class="card-3d">
            <h3>☀️ MORNING (AM) — NEW TESTAMENT</h3>
            <p style="font-size: 1.2em; font-weight: bold;">{am_nt}</p>
        </div>
        """, unsafe_allow_html=True)

        with st.expander("📸 Scan AM Notebook Photo (Optional)"):
            am_pic = st.file_uploader("Upload AM Notebook Page:", type=["jpg", "jpeg", "png"], key="up_am")
            if am_pic is not None:
                st.image(am_pic, width=260)
                if st.button("🔍 Read AM Photo", key="ocr_am_btn"):
                    with st.spinner("Reading AM notebook..."):
                        ok, txt_am = read_notebook_image(am_pic)
                    if ok:
                        st.session_state["am_ocr_text"] = txt_am
                        u["ocr_scans"] = u.get("ocr_scans", 0) + 1
                        save_db(db)
                        st.rerun()
                    else:
                        st.warning(txt_am)

        am_verse = st.text_input("💎 AM Rhema Verse:", key="am_verse_in", placeholder="e.g., Matthew 6:33...")
        am_note = st.text_area(
            "✍️ AM Reflection & Morning Prayer:",
            value=st.session_state["am_ocr_text"],
            key="am_note_in",
            height=150,
            placeholder="What did God speak to you this morning?"
        )

        if st.button("☀️ Save AM Devotion (+50 XP)", key="btn_save_am"):
            if not am_note.strip() and not am_verse.strip():
                st.warning("Write your AM Rhema verse or reflection first!")
            else:
                streak_res = update_user_streak(u)
                u.setdefault("devotions", []).append({
                    "date": str(date.today()),
                    "plan_day": f"Day {day_id} ({m_day})",
                    "session": "☀️ AM (New Testament)",
                    "passage": am_nt,
                    "verse": am_verse.strip(),
                    "reflection": am_note.strip(),
                })
                u["am_count"] = u.get("am_count", 0) + 1
                u["xp"] = u.get("xp", 0) + 50
                unlocked_new = evaluate_user_badges(db, selected_user)
                save_db(db)
                st.session_state["am_ocr_text"] = ""
                if unlocked_new:
                    st.session_state["victory_trigger"] = True
                    st.balloons()
                if streak_res == "grace_used":
                    st.info("🛡️ Monthly Grace Pass protected your daily streak!")
                st.success("☀️ AM Devotion Saved! +50 XP awarded!")
                st.rerun()

    # RIGHT COLUMN: EVENING (PM) — OLD TESTAMENT
    with col_pm:
        st.markdown(f"""
        <div class="card-3d">
            <h3>🌙 EVENING (PM) — OLD TESTAMENT</h3>
            <p style="font-size: 1.2em; font-weight: bold;">{pm_ot}</p>
        </div>
        """, unsafe_allow_html=True)

        with st.expander("📸 Scan PM Notebook Photo (Optional)"):
            pm_pic = st.file_uploader("Upload PM Notebook Page:", type=["jpg", "jpeg", "png"], key="up_pm")
            if pm_pic is not None:
                st.image(pm_pic, width=260)
                if st.button("🔍 Read PM Photo", key="ocr_pm_btn"):
                    with st.spinner("Reading PM notebook..."):
                        ok, txt_pm = read_notebook_image(pm_pic)
                    if ok:
                        st.session_state["pm_ocr_text"] = txt_pm
                        u["ocr_scans"] = u.get("ocr_scans", 0) + 1
                        save_db(db)
                        st.rerun()
                    else:
                        st.warning(txt_pm)

        pm_verse = st.text_input("💎 PM Rhema Verse:", key="pm_verse_in", placeholder="e.g., Psalm 91:1–2...")
        pm_note = st.text_area(
            "✍️ PM Reflection & Evening Gratitude:",
            value=st.session_state["pm_ocr_text"],
            key="pm_note_in",
            height=150,
            placeholder="What did God speak to you tonight?"
        )

        if st.button("🌙 Save PM Devotion (+50 XP)", key="btn_save_pm"):
            if not pm_note.strip() and not pm_verse.strip():
                st.warning("Write your PM Rhema verse or reflection first!")
            else:
                streak_res = update_user_streak(u)
                u.setdefault("devotions", []).append({
                    "date": str(date.today()),
                    "plan_day": f"Day {day_id} ({m_day})",
                    "session": "🌙 PM (Old Testament)",
                    "passage": pm_ot,
                    "verse": pm_verse.strip(),
                    "reflection": pm_note.strip(),
                })
                u["pm_count"] = u.get("pm_count", 0) + 1
                u["xp"] = u.get("xp", 0) + 50
                unlocked_new = evaluate_user_badges(db, selected_user)
                save_db(db)
                st.session_state["pm_ocr_text"] = ""
                if unlocked_new:
                    st.session_state["victory_trigger"] = True
                    st.balloons()
                if streak_res == "grace_used":
                    st.info("🛡️ Monthly Grace Pass protected your daily streak!")
                st.success("🌙 PM Devotion Saved! +50 XP awarded!")
                st.rerun()

    # PAST DEVOTIONS VIEWER & EDITOR
    st.divider()
    with st.expander("📚 Browse & Edit My Past Devotion Entries"):
        past_list = u.get("devotions", [])
        if not past_list:
            st.info("No saved devotion entries yet. Your AM & PM check-ins will appear here!")
        else:
            options = [
                f"#{i+1} | {entry.get('date')} | {entry.get('session', 'Devotion')} ({entry.get('passage', '')})"
                for i, entry in enumerate(past_list)
            ]
            chosen_idx = st.selectbox("Select an entry to view or edit:", range(len(options)), format_func=lambda idx: options[idx], index=len(options) - 1)
            target_entry = past_list[chosen_idx]
            edit_v = st.text_input("Edit Rhema Verse:", value=target_entry.get("verse", ""), key=f"ed_v_{chosen_idx}")
            edit_r = st.text_area("Edit Reflection:", value=target_entry.get("reflection", ""), height=130, key=f"ed_r_{chosen_idx}")
            if st.button("💾 Save Changes to Entry", key=f"save_ed_{chosen_idx}"):
                target_entry["verse"] = edit_v.strip()
                target_entry["reflection"] = edit_r.strip()
                save_db(db)
                st.success("Past devotion entry updated!")
                st.rerun()

# ------------------------------------------------------------------------------
# TAB 2: FAMILY ALTAR TRACKER (WITH HAPPY & SAD HEART CHECK-INS!)
# ------------------------------------------------------------------------------
with tab2:
    user_team = u["team"]
    team_members = [name for name, info in db["users"].items() if info.get("team") == user_team]
    altar_history = db.setdefault("family_altar", {}).setdefault(user_team, [])

    st.markdown(f"""
    <div class="card-3d">
        <h2>🏡 {user_team} — Family Altar & Heart Check-In</h2>
        <p>Total Family Altar Sessions in 2027: <b>{len(altar_history)} / 52 Weeks</b></p>
    </div>
    """, unsafe_allow_html=True)

    fa1, fa2 = st.columns([3, 2])
    with fa1:
        altar_date = st.date_input("📅 Family Altar Date:", value=date.today())
        altar_leader = st.selectbox("🎤 Who Led Today's Family Altar?", team_members if team_members else [selected_user])
        altar_scripture = st.text_input("📖 Scripture Passage Read Together:", placeholder="e.g., Psalm 91 or Joshua 24:15")

        c_hap, c_sad = st.columns(2)
        altar_happy = c_hap.text_area("😊 What made you happy today?", height=95, placeholder="Share wins, blessings, or joyful moments...")
        altar_sad = c_sad.text_area("😢 What made you sad today?", height=95, placeholder="Share burdens, disappointments, or heavy moments...")

        altar_prayers = st.text_area("🙏 Family Prayer Requests & Declarations:", height=95, placeholder="Write what your family prayed for today...")
        altar_answered = st.text_input("🙌 Answered Prayers / Testimonies (Optional):", placeholder="Record any breakthrough or answered prayer...")

        if st.button("🔥 Record Family Altar Session (+150 XP)"):
            if not altar_scripture.strip() and not altar_prayers.strip() and not altar_happy.strip():
                st.warning("Please fill in your Scripture, happy/sad check-in, or prayer note first.")
            else:
                altar_history.append({
                    "date": str(altar_date),
                    "leader": altar_leader,
                    "scripture": altar_scripture.strip(),
                    "happy": altar_happy.strip(),
                    "sad": altar_sad.strip(),
                    "prayers": altar_prayers.strip(),
                    "answered": altar_answered.strip(),
                })
                for member in team_members:
                    db["users"][member]["xp"] = db["users"][member].get("xp", 0) + (150 if member == selected_user else 75)
                unlocked_new = evaluate_user_badges(db, selected_user)
                save_db(db)
                if unlocked_new:
                    st.session_state["victory_trigger"] = True
                    st.balloons()
                st.success(f"🏡 Family Altar saved for {user_team}! +150 XP awarded!")
                st.rerun()

    with fa2:
        st.markdown("### 📜 Recent Family Altar Memories")
        if not altar_history:
            st.info("No Family Altar entries yet. Gather the family and log your first session!")
        else:
            for item in reversed(altar_history[-5:]):
                hap_html = f"<br>😊 <b>Happy:</b> {item['happy']}" if item.get("happy") else ""
                sad_html = f"<br>😢 <b>Sad:</b> {item['sad']}" if item.get("sad") else ""
                ans_html = f"<br>🙌 <b>Answered:</b> {item['answered']}" if item.get("answered") else ""
                st.markdown(f"""
                <div class="card-3d">
                    <b>📅 {item['date']}</b> • Led by <b>{item['leader']}</b><br>
                    📖 <i>{item['scripture']}</i>{hap_html}{sad_html}<br>
                    🙏 {item['prayers']}{ans_html}
                </div>
                """, unsafe_allow_html=True)
# ------------------------------------------------------------------------------
# TAB 3: PRAYER REQUEST BOARD (SHARED TEAM & CHURCH INTERCESSION)
# ------------------------------------------------------------------------------
with tab3:
    st.markdown("### 🙏 Prayer Request Board — Stand in Faith Together")
    st.caption("Post prayer requests for your family/cell team or all of RCC Island Park, and tap '🙏 I Prayed (+10 XP)' to encourage one another!")

    pb_form, pb_feed = st.columns([2, 3])
    with pb_form:
        st.markdown('<div class="card-3d"><b>✍️ Post a New Prayer Request</b></div>', unsafe_allow_html=True)
        pr_scope = st.radio("Share With:", ["🏛️ Whole Church (RCC Island Park)", f"👥 My Team Only ({u['team']})"])
        pr_text = st.text_area("Prayer Request Details:", height=120, placeholder="How can your family or church pray for you today?")
        if st.button("📣 Post to Prayer Request Board (+25 XP)"):
            if not pr_text.strip():
                st.warning("Write your prayer request before posting.")
            else:
                db.setdefault("prayer_board", []).append({
                    "id": f"pr_{int(datetime.now().timestamp())}",
                    "date": str(date.today()),
                    "author": selected_user,
                    "team": u["team"],
                    "scope": "church" if "Whole Church" in pr_scope else "team",
                    "request": pr_text.strip(),
                    "prayed_by": [],
                    "status": "Active",
                })
                u["xp"] = u.get("xp", 0) + 25
                save_db(db)
                st.success("🙏 Posted to the Prayer Request Board! (+25 XP)")
                st.rerun()

    with pb_feed:
        filter_view = st.selectbox("Filter Prayer Requests:", ["All Visible Requests", "Active Only", "🙌 Answered Testimonies"])
        all_prayers = db.get("prayer_board", [])
        visible_prayers = [
            p for p in reversed(all_prayers)
            if p.get("scope") == "church" or p.get("team") == u["team"]
        ]
        if filter_view == "Active Only":
            visible_prayers = [p for p in visible_prayers if p.get("status") != "Answered"]
        elif filter_view == "🙌 Answered Testimonies":
            visible_prayers = [p for p in visible_prayers if p.get("status") == "Answered"]

        if not visible_prayers:
            st.info("No prayer requests in this view yet. Be the first to post a prayer request on the left!")
        else:
            for p_idx, p_item in enumerate(visible_prayers):
                prayed_list = p_item.setdefault("prayed_by", [])
                is_answered = p_item.get("status") == "Answered"
                badge_tag = "🙌 ANSWERED" if is_answered else ("🏛️ Church-Wide" if p_item.get("scope") == "church" else f"👥 {p_item.get('team')}")
                card_cls = "badge-unlocked" if is_answered else "card-3d"

                st.markdown(f"""
                <div class="{card_cls}" style="text-align: left;">
                    <b>👤 {p_item.get('author')}</b> ({p_item.get('team')}) • <i>{p_item.get('date')}</i> • <b>[{badge_tag}]</b><br><br>
                    {p_item.get('request')}<br><br>
                    🙏 <b>Prayed by {len(prayed_list)} believer(s):</b> {', '.join(prayed_list) if prayed_list else 'Be the first to pray!'}
                </div>
                """, unsafe_allow_html=True)

                b1, b2 = st.columns(2)
                if selected_user not in prayed_list:
                    if b1.button("🙏 I Prayed (+10 XP)", key=f"pray_btn_{p_item.get('id', p_idx)}"):
                        prayed_list.append(selected_user)
                        u["prayers_offered"] = u.get("prayers_offered", 0) + 1
                        u["xp"] = u.get("xp", 0) + 10
                        unlocked_new = evaluate_user_badges(db, selected_user)
                        save_db(db)
                        if unlocked_new:
                            st.session_state["victory_trigger"] = True
                            st.balloons()
                        st.rerun()
                else:
                    b1.caption("✅ You prayed for this request")

                if not is_answered and (p_item.get("author") == selected_user or u.get("role") == "Team Leader"):
                    if b2.button("🙌 Mark Answered! (+50 XP)", key=f"ans_btn_{p_item.get('id', p_idx)}"):
                        p_item["status"] = "Answered"
                        u["xp"] = u.get("xp", 0) + 50
                        unlocked_new = evaluate_user_badges(db, selected_user)
                        save_db(db)
                        if unlocked_new:
                            st.session_state["victory_trigger"] = True
                            st.balloons()
                        st.rerun()

# ------------------------------------------------------------------------------
# TAB 4: 3D TROPHY & BADGE HALL
# ------------------------------------------------------------------------------
with tab4:
    st.markdown("### 🏆 Hall of Trophies & Unlocked Badges")
    st.caption("Every daily devotion, notebook OCR scan, Prayer Board intercession, and Family Altar session unlocks 3D badges!")

    unlocked_list = u.get("badges", [])
    cols = st.columns(2)
    for idx, (b_id, b_title, b_desc) in enumerate(BADGES):
        col = cols[idx % 2]
        if b_id in unlocked_list:
            col.markdown(f"""
            <div class="badge-unlocked">
                <h3>✅ {b_title}</h3>
                <p>{b_desc}</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            col.markdown(f"""
            <div class="badge-locked">
                <h3>🔒 {b_title}</h3>
                <p>{b_desc}</p>
            </div>
            """, unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# TAB 5: TEAM LEADER OVERSIGHT BOARD (FAMILIES & CELL GROUPS)
# ------------------------------------------------------------------------------
with tab5:
    st.markdown("### 👥 Team & Family Oversight Board (RCC Island Park)")
    if u.get("role") != "Team Leader":
        st.info("Tip: Switch your role to 'Team Leader' when signing up to oversee all cell/family teams.")

    inspect_team = st.selectbox("Select Team / Family to Inspect:", db["teams"], index=db["teams"].index(u["team"]) if u["team"] in db["teams"] else 0)
    t_altars = db.get("family_altar", {}).get(inspect_team, [])
    st.markdown(f"""
    <div class="card-3d">
        <h3>📊 {inspect_team} — Team Pulse</h3>
        <p>Total Family Altar Sessions Completed: <b>{len(t_altars)} / 52</b></p>
    </div>
    """, unsafe_allow_html=True)

    members_in_team = [(k, v) for k, v in db["users"].items() if v.get("team") == inspect_team]
    if not members_in_team:
        st.warning("No members registered under this team yet. Invite your cell members to join from the sidebar!")
    else:
        for m_name, m_data in members_in_team:
            m_lvl = (m_data.get("xp", 0) // 250) + 1
            last_dev = m_data["devotions"][-1]["date"] if m_data.get("devotions") else "None yet"
            st.markdown(f"""
            <div class="card-3d">
                <b>👤 {m_name}</b> ({m_data.get('role', 'Member')}) — <b>Level {m_lvl} ({m_data.get('xp', 0)} XP)</b><br>
                🔥 Streak: <b>{m_data.get('streak', 0)}d</b> ({m_data.get('devotion_days', 0)} total) &nbsp;|&nbsp;
                ☀️ AM: <b>{m_data.get('am_count', 0)}</b> &nbsp;|&nbsp;
                🌙 PM: <b>{m_data.get('pm_count', 0)}</b> &nbsp;|&nbsp;
                🙏 Prayers: <b>{m_data.get('prayers_offered', 0)}</b> &nbsp;|&nbsp;
                🏆 Badges: <b>{len(m_data.get('badges', []))}</b> &nbsp;|&nbsp;
                📅 Last Check-In: <b>{last_dev}</b>
            </div>
            """, unsafe_allow_html=True)
# ------------------------------------------------------------------------------
# TAB 6: CHURCH-WIDE TEAM & FAMILY LEADERBOARD + WEDNESDAY QR CODE
# ------------------------------------------------------------------------------
with tab6:
    st.markdown("### 🏅 RCC Island Park — Church-Wide Team & Family Leaderboard")
    st.caption("Teams earn points from every member's daily devotions, badges, and Family Altar sessions (+100 Team Bonus XP per Altar)!")

    leaderboard_rows = []
    for t_name in db.get("teams", []):
        t_members = [info for info in db.get("users", {}).values() if info.get("team") == t_name]
        member_count = len(t_members)
        member_xp = sum(m.get("xp", 0) for m in t_members)
        altar_count = len(db.get("family_altar", {}).get(t_name, []))
        total_dev_days = sum(m.get("devotion_days", 0) for m in t_members)
        total_badges = sum(len(m.get("badges", [])) for m in t_members)

        team_score = member_xp + (altar_count * 100)
        avg_xp = int(team_score / member_count) if member_count > 0 else 0

        leaderboard_rows.append({
            "team": t_name,
            "members": member_count,
            "score": team_score,
            "avg_xp": avg_xp,
            "dev_days": total_dev_days,
            "altars": altar_count,
            "badges": total_badges,
        })

    leaderboard_rows.sort(key=lambda x: x["score"], reverse=True)
    top_score = max((r["score"] for r in leaderboard_rows), default=1)
    if top_score <= 0:
        top_score = 1

    rank_medals = ["🥇 1ST PLACE", "🥈 2ND PLACE", "🥉 3RD PLACE"]
    for idx, row in enumerate(leaderboard_rows):
        medal = rank_medals[idx] if idx < 3 else f"#{idx + 1} RANK"
        is_my_team = " ⭐ (YOUR TEAM)" if row["team"] == u["team"] else ""
        card_class = "badge-unlocked" if idx == 0 else "card-3d"

        st.markdown(f"""
        <div class="{card_class}" style="text-align: left;">
            <h3>{medal} — {row['team']}{is_my_team}</h3>
            <p>
                ⚡ <b>Total Team Score: {row['score']:,} XP</b> &nbsp;|&nbsp;
                👥 Members: <b>{row['members']}</b> &nbsp;|&nbsp;
                📊 Avg/Member: <b>{row['avg_xp']:,} XP</b><br>
                🔥 Combined Devotion Days: <b>{row['dev_days']}</b> &nbsp;|&nbsp;
                🏡 Family Altars: <b>{row['altars']}</b> &nbsp;|&nbsp;
                🏆 Badges: <b>{row['badges']}</b>
            </p>
        </div>
        """, unsafe_allow_html=True)
        st.progress(min(1.0, row["score"] / top_score))

    st.divider()
    st.markdown("### 🌟 Top 5 Individual Quest Heroes (Across All Teams)")
    all_heroes = [
        (name, info.get("team", ""), info.get("xp", 0), info.get("streak", 0))
        for name, info in db.get("users", {}).items()
    ]
    all_heroes.sort(key=lambda x: x[2], reverse=True)

    for rank_i, (h_name, h_team, h_xp, h_streak) in enumerate(all_heroes[:5], 1):
        h_lvl = (h_xp // 250) + 1
        st.markdown(f"""
        <div class="card-3d" style="padding: 12px 18px;">
            <b>#{rank_i} {h_name}</b> ({h_team}) — <b>Level {h_lvl} ({h_xp:,} XP)</b> &nbsp;|&nbsp; 🔥 <b>{h_streak}-Day Streak</b>
        </div>
        """, unsafe_allow_html=True)

    st.divider()
    st.markdown("### 📲 Wednesday Prayer Night Announcement — Join & Form Your Team!")
    APP_PUBLIC_URL = "https://bible-island-quest-2027-ztfmcztksh2wgxu4j4zm.streamlit.app/"

    qr_col, guide_col = st.columns([1.2, 2])
    with qr_col:
        try:
            import io
            import qrcode
            qr = qrcode.QRCode(version=1, box_size=8, border=2)
            qr.add_data(APP_PUBLIC_URL)
            qr.make(fit=True)
            qr_img = qr.make_image(fill_color="#0F172A", back_color="#FFFFFF").convert("RGB")
            buf = io.BytesIO()
            qr_img.save(buf, format="PNG")
            st.image(buf.getvalue(), caption="Scan to Join Bible Island Quest 2027", use_container_width=True)
            st.download_button(
                label="🖨️ Download Printable QR Code (.png)",
                data=buf.getvalue(),
                file_name="RCC_Island_Park_Bible_Quest_QR.png",
                mime="image/png",
                use_container_width=True,
            )
        except ImportError:
            st.info(f"Share this link with RCC Island Park:\n\n{APP_PUBLIC_URL}")

    with guide_col:
        st.markdown(f"""
        <div class="card-3d" style="text-align: left;">
            <h3>🚀 3-Step Quick Start for Cell Leaders & Families</h3>
            <p>
                <b>1. Scan the QR Code</b> (or open <code>{APP_PUBLIC_URL}</code>) in Chrome/Safari and tap <b>Add to Home Screen</b>.<br><br>
                <b>2. Form Your Family or Cell Team:</b> Open the top-left sidebar → tap <b>➕ New Member / Family Sign-Up</b> → pick an existing team or select <b>+ Create New Team</b> and set your <b>4-digit PIN</b>.<br><br>
                <b>3. Check In Together All Year:</b> Log <b>AM & PM readings</b>, share on the <b>Prayer Request Board</b>, and record weekly <b>Family Altars</b>!
            </p>
        </div>
        """, unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# TAB 7: 2027 YEAR-END SPIRITUAL & FAMILY ALTAR SUMMARY
# ------------------------------------------------------------------------------
with tab7:
    st.markdown("### 📜 2027 Year-End Spiritual & Family Altar Summary")
    st.caption("Automatically compiles all your typed devotions, OCR-scanned notebook pages, Rhema verses, and Family Altar heart check-ins.")

    summary_txt = build_year_end_summary(db, selected_user)
    st.download_button(
        label="📥 Download My 2027 Year-End Summary (.txt)",
        data=summary_txt,
        file_name=f"Bible_Island_Quest_2027_Summary_{selected_user.replace(' ', '_')}.txt",
        mime="text/plain"
    )
    st.text_area("Live Year-End Summary Preview:", value=summary_txt, height=420)
