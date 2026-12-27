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
    html, body, [class*="css"], .stMarkdown, p, label, li, span, div {{
        font-size: {font_px}px !important;
        color: {txt};
    }}
    h1 {{ font-size: {int(font_px * 1.85)}px !important; color: {pri} !important; text-shadow: 1px 2px 0px {shd}; }}
    h2 {{ font-size: {int(font_px * 1.45)}px !important; color: {pri} !important; }}
    h3 {{ font-size: {int(font_px * 1.2)}px !important; color: {acc} !important; }}

    .stApp {{ background-color: {bg}; }}

    .card-3d {{
        background: {card};
        border: 2px solid {pri};
        border-radius: 18px;
        padding: 20px 24px;
        margin-bottom: 16px;
        box-shadow: 0 8px 0 {shd}, 0 14px 24px rgba(0,0,0,0.12);
        transition: transform 0.15s ease;
    }}
    .card-3d:hover {{ transform: translateY(-2px); }}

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
    .stButton > button:hover {{ transform: translateY(-2px) !important; filter: brightness(1.07); }}
    .stButton > button:active {{ transform: translateY(4px) !important; box-shadow: 0 2px 0 {shd} !important; }}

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

    textarea, input {{
        font-size: {font_px}px !important;
        border-radius: 12px !important;
        border: 2px solid {shd} !important;
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

def inject_audio_engine(bgm_style: str, sfx_enabled: bool, play_victory: bool = False):
    mode_js = "piano" if "Piano" in bgm_style else ("musicbox" if "Music Box" in bgm_style else "off")
    sfx_js = "true" if sfx_enabled else "false"
    vic_js = "true" if play_victory else "false"

    html = f"""
    <script>
    (function() {{
        const bgmMode = "{mode_js}";
        const sfxOn = {sfx_js};
        const playVictory = {vic_js};
        const parentWin = window.parent;

        if (!parentWin._altarAudioCtx) {{
            const AudioCtx = parentWin.AudioContext || parentWin.webkitAudioContext;
            if (AudioCtx) parentWin._altarAudioCtx = new AudioCtx();
        }}
        const ctx = parentWin._altarAudioCtx;
        if (!ctx) return;

        function resumeCtx() {{
            if (ctx.state === 'suspended') ctx.resume();
        }}

        function playPianoNote(freq, time, dur, vol, waveType) {{
            const osc1 = ctx.createOscillator();
            const osc2 = ctx.createOscillator();
            const gain = ctx.createGain();
            osc1.type = waveType || 'triangle';
            osc2.type = 'sine';
            osc1.frequency.setValueAtTime(freq, time);
            osc2.frequency.setValueAtTime(freq * 2, time);

            const subGain = ctx.createGain();
            subGain.gain.setValueAtTime(0.25, time);
            osc2.connect(subGain);

            gain.gain.setValueAtTime(0.001, time);
            gain.gain.linearRampToValueAtTime(vol, time + 0.03);
            gain.gain.exponentialRampToValueAtTime(0.0008, time + dur);

            osc1.connect(gain);
            subGain.connect(gain);
            gain.connect(ctx.destination);

            osc1.start(time);
            osc2.start(time);
            osc1.stop(time + dur + 0.05);
            osc2.stop(time + dur + 0.05);
        }}

        function playClick() {{
            if (!sfxOn) return;
            resumeCtx();
            playPianoNote(783.99, ctx.currentTime, 0.11, 0.12, 'triangle');
        }}

        if (!parentWin._altarClickBound) {{
            parentWin.document.addEventListener('click', function(e) {{
                if (e.target.closest('button')) playClick();
            }}, true);
            parentWin._altarClickBound = true;
        }}

        if (playVictory && sfxOn) {{
            resumeCtx();
            const fanfare = [587.33, 739.99, 880.00, 1174.66, 1479.98];
            fanfare.forEach((f, idx) => {{
                playPianoNote(f, ctx.currentTime + idx * 0.09, 0.65, 0.16, 'triangle');
            }});
        }}

        if (parentWin._altarBgmTimer) {{
            clearInterval(parentWin._altarBgmTimer);
            parentWin._altarBgmTimer = null;
        }}

        const melodyD = [
            [146.83, 369.99], [0, 440.00], [0, 587.33], [0, 659.25],
            [0, 739.99], [0, 880.00], [0, 587.33], [0, 440.00],
            [138.59, 329.63], [0, 440.00], [0, 554.37], [0, 659.25],
            [0, 739.99], [0, 659.25], [0, 554.37], [0, 440.00],
            [123.47, 293.66], [0, 369.99], [0, 440.00], [0, 587.33],
            [0, 659.25], [0, 739.99], [0, 587.33], [0, 440.00],
            [98.00, 246.94], [0, 293.66], [0, 369.99], [0, 440.00],
            [0, 493.88], [0, 440.00], [0, 369.99], [0, 293.66]
        ];

        function tickMelody() {{
            if (bgmMode === "off") return;
            resumeCtx();
            const step = (parentWin._melodyStep || 0) % melodyD.length;
            parentWin._melodyStep = step + 1;
            const [bass, treble] = melodyD[step];
            const now = ctx.currentTime;
            const mult = (bgmMode === "musicbox") ? 2.0 : 1.0;
            const wave = (bgmMode === "musicbox") ? 'sine' : 'triangle';

            if (bass > 0 && bgmMode === "piano") {{
                playPianoNote(bass, now, 2.6, 0.055, 'sine');
            }}
            if (treble > 0) {{
                playPianoNote(treble * mult, now, 1.35, 0.055, wave);
            }}
        }}

        if (bgmMode !== "off") {{
            tickMelody();
            parentWin._altarBgmTimer = setInterval(tickMelody, 380);
        }}
    }})();
    </script>
    """
    components.html(html, height=0, width=0)
