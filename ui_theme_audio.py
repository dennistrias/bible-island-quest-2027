import streamlit as st
import streamlit.components.v1 as components

THEMES = {
    "☀️ Warm Honey & Sage (Homey)": {
        "bg": "#FDF8F2", "card": "#FFFDF9", "primary": "#4D7C5F",
        "accent": "#D97706", "text": "#2D2620", "shadow": "#C8B8A6"
    },
    "👑 Royal Sapphire & Gold (Lively 3D)": {
        "bg": "#EFF6FF", "card": "#FFFFFF", "primary": "#1D4ED8",
        "accent": "#F59E0B", "text": "#0F172A", "shadow": "#93C5FD"
    },
    "🌅 Sunrise Coral & Peach (Joyful)": {
        "bg": "#FFF7ED", "card": "#FFFFFF", "primary": "#EA580C",
        "accent": "#E11D48", "text": "#292524", "shadow": "#FDBA74"
    },
    "🌿 Emerald Meadow (Refreshing)": {
        "bg": "#ECFDF5", "card": "#FFFFFF", "primary": "#059669",
        "accent": "#0284C7", "text": "#064E3B", "shadow": "#6EE7B7"
    },
    "💜 Lavender Grace (Gentle)": {
        "bg": "#F5F3FF", "card": "#FFFFFF", "primary": "#7C3AED",
        "accent": "#DB2777", "text": "#2E1065", "shadow": "#C4B5FD"
    },
    "🌊 Ocean Turquoise (Bright)": {
        "bg": "#ECFEFF", "card": "#FFFFFF", "primary": "#0891B2",
        "accent": "#F97316", "text": "#164E63", "shadow": "#67E8F9"
    },
    "🌹 Rose & Terracotta (Warm Family)": {
        "bg": "#FFF1F2", "card": "#FFFFFF", "primary": "#BE123C",
        "accent": "#D97706", "text": "#4C0519", "shadow": "#FDA4AF"
    },
    "🌌 Midnight Neon (RPG Gamer)": {
        "bg": "#0F172A", "card": "#1E293B", "primary": "#38BDF8",
        "accent": "#FBBF24", "text": "#F8FAFC", "shadow": "#020617"
    },
}

def apply_3d_theme(theme_cfg: dict, font_px: int):
    bg = theme_cfg["bg"]
    card = theme_cfg["card"]
    pri = theme_cfg["primary"]
    acc = theme_cfg["accent"]
    txt = theme_cfg["text"]
    shd = theme_cfg["shadow"]

    css = f"""
    <style>
    /* Global Accessible Font Scaling (Grandma & Grandpa Friendly!) */
    html, body, [class*="css"], .stMarkdown, p, label, li, span, div {{
        font-size: {font_px}px !important;
        color: {txt};
    }}
    h1 {{ font-size: {int(font_px * 1.85)}px !important; color: {pri} !important; text-shadow: 1px 2px 0px {shd}; }}
    h2 {{ font-size: {int(font_px * 1.45)}px !important; color: {pri} !important; }}
    h3 {{ font-size: {int(font_px * 1.2)}px !important; color: {acc} !important; }}

    .stApp {{
        background-color: {bg};
    }}

    /* 3D Raised Card Containers */
    .card-3d {{
        background: {card};
        border: 2px solid {pri};
        border-radius: 18px;
        padding: 20px 24px;
        margin-bottom: 16px;
        box-shadow: 0 8px 0 {shd}, 0 14px 24px rgba(0,0,0,0.12);
        transition: transform 0.15s ease;
    }}
    .card-3d:hover {{
        transform: translateY(-2px);
    }}

    /* 3D Glossy Tactile Buttons */
    .stButton > button {{
        background: linear-gradient(180deg, {pri} 0%, {acc} 140%) !important;
        color: #FFFFFF !important;
        font-weight: 800 !important;
        font-size: {font_px}px !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 12px 22px !important;
        box-shadow: 0 6px 0 {shd}, 0 10px 16px rgba(0,0,0,0.18) !important;
        transition: all 0.1s ease !important;
    }}
    .stButton > button:hover {{
        transform: translateY(-2px) !important;
        filter: brightness(1.07);
    }}
    .stButton > button:active {{
        transform: translateY(4px) !important;
        box-shadow: 0 2px 0 {shd} !important;
    }}

    /* 3D Badge Shields */
    .badge-unlocked {{
        background: linear-gradient(145deg, {card}, {bg});
        border: 3px solid {acc};
        border-radius: 16px;
        padding: 14px;
        text-align: center;
        box-shadow: 0 7px 0 {acc}, 0 12px 20px rgba(0,0,0,0.15);
        margin-bottom: 12px;
    }}
    .badge-locked {{
        background: {card};
        border: 2px dashed {shd};
        border-radius: 16px;
        padding: 14px;
        text-align: center;
        opacity: 0.65;
        margin-bottom: 12px;
    }}

    /* Larger Inputs & Textareas for Easy Reading */
    textarea, input {{
        font-size: {font_px}px !important;
        border-radius: 12px !important;
        border: 2px solid {shd} !important;
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

def inject_audio_engine(bgm_enabled: bool, sfx_enabled: bool, play_victory: bool = False):
    """
    Web Audio API Engine:
    - Gentle, peaceful Scripture-reading ambient pad loop (when BGM is ON)
    - Tactile click chime on every button press (when SFX is ON)
    - Joyful victory fanfare when a badge or level-up is unlocked!
    """
    bgm_js = "true" if bgm_enabled else "false"
    sfx_js = "true" if sfx_enabled else "false"
    vic_js = "true" if play_victory else "false"

    html = f"""
    <script>
    (function() {{
        const bgmOn = {bgm_js};
        const sfxOn = {sfx_js};
        const playVictory = {vic_js};
        const parentWin = window.parent;

        if (!parentWin._altarAudioCtx) {{
            const AudioCtx = parentWin.AudioContext || parentWin.webkitAudioContext;
            if (AudioCtx) {{
                parentWin._altarAudioCtx = new AudioCtx();
            }}
        }}
        const ctx = parentWin._altarAudioCtx;
        if (!ctx) return;

        function resumeCtx() {{
            if (ctx.state === 'suspended') ctx.resume();
        }}

        // 1. Tactile Button Click Sound
        function playClick() {{
            if (!sfxOn) return;
            resumeCtx();
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = 'triangle';
            osc.frequency.setValueAtTime(520, ctx.currentTime);
            osc.frequency.exponentialRampToValueAtTime(880, ctx.currentTime + 0.07);
            gain.gain.setValueAtTime(0.12, ctx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.08);
            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start();
            osc.stop(ctx.currentTime + 0.08);
        }}

        // Attach click listener to parent document buttons once
        if (!parentWin._altarClickBound) {{
            parentWin.document.addEventListener('click', function(e) {{
                if (e.target.closest('button')) {{
                    playClick();
                }}
            }}, true);
            parentWin._altarClickBound = true;
        }}

        // 2. Celebratory Victory Fanfare (Badge / Streak Milestone!)
        if (playVictory && sfxOn) {{
            resumeCtx();
            const notes = [523.25, 659.25, 783.99, 1046.50]; // C5 - E5 - G5 - C6
            notes.forEach((freq, i) => {{
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.type = 'sine';
                const t0 = ctx.currentTime + i * 0.11;
                osc.frequency.setValueAtTime(freq, t0);
                gain.gain.setValueAtTime(0.18, t0);
                gain.gain.exponentialRampToValueAtTime(0.001, t0 + 0.45);
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.start(t0);
                osc.stop(t0 + 0.46);
            }});
        }}

        // 3. Peaceful Ambient Scripture Reading BGM (Warm Major9 Pad Chords)
        if (parentWin._altarBgmTimer) {{
            clearInterval(parentWin._altarBgmTimer);
            parentWin._altarBgmTimer = null;
        }}

        function playWarmChord() {{
            if (!bgmOn) return;
            resumeCtx();
            const chords = [
                [261.63, 329.63, 392.00, 493.88], // Cmaj7
                [220.00, 261.63, 329.63, 392.00], // Am7
                [174.61, 220.00, 261.63, 329.63], // Fmaj7
                [196.00, 246.94, 293.66, 392.00], // G6
            ];
            const idx = (parentWin._chordStep || 0) % chords.length;
            parentWin._chordStep = idx + 1;
            chords[idx].forEach((freq) => {{
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.type = 'sine';
                const now = ctx.currentTime;
                osc.frequency.setValueAtTime(freq, now);
                gain.gain.setValueAtTime(0.001, now);
                gain.gain.linearRampToValueAtTime(0.035, now + 1.2);
                gain.gain.exponentialRampToValueAtTime(0.0008, now + 4.4);
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.start(now);
                osc.stop(now + 4.5);
            }});
        }}

        if (bgmOn) {{
            playWarmChord();
            parentWin._altarBgmTimer = setInterval(playWarmChord, 4200);
        }}
    }})();
    </script>
    """
    components.html(html, height=0, width=0)
