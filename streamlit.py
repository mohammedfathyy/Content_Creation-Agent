import streamlit as st
import httpx
import json
import os
import time

# ─────────────────────────────────────────────
#  Page config
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Content Creation Agent",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
/* ── Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ── Root variables ── */
:root {
    --bg-primary:    #0d0f1a;
    --bg-secondary:  #13162a;
    --bg-card:       #181c30;
    --accent:        #7c6af7;
    --accent-bright: #a78bfa;
    --accent-glow:   rgba(124, 106, 247, 0.25);
    --success:       #22d3a8;
    --warning:       #f59e0b;
    --danger:        #f87171;
    --text-primary:  #f1f5f9;
    --text-secondary:#94a3b8;
    --border:        rgba(124, 106, 247, 0.18);
}

/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
    background-color: var(--bg-primary) !important;
    color: var(--text-primary) !important;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d0f1a 0%, #11143a 100%) !important;
    border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] * { color: var(--text-primary) !important; }

/* ── Hero banner ── */
.hero {
    background: linear-gradient(135deg, #1a1040 0%, #0e1535 50%, #0d0f1a 100%);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 2.5rem 3rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '';
    position: absolute; inset: 0;
    background: radial-gradient(ellipse at 30% 50%, var(--accent-glow) 0%, transparent 65%);
    pointer-events: none;
}
.hero h1 { font-size: 2.4rem; font-weight: 800; margin: 0 0 0.4rem 0; letter-spacing: -0.5px; }
.hero p  { font-size: 1.05rem; color: var(--text-secondary); margin: 0; }

/* ── Step cards ── */
.step-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    position: relative;
    transition: border-color 0.25s;
}
.step-card:hover { border-color: var(--accent); }
.step-badge {
    display: inline-flex; align-items: center; justify-content: center;
    width: 32px; height: 32px;
    background: linear-gradient(135deg, var(--accent), #5b4fcf);
    border-radius: 8px;
    font-weight: 700; font-size: 0.9rem;
    margin-right: 0.6rem;
}
.step-title {
    font-size: 1.1rem; font-weight: 600; display: inline;
}
.step-desc { color: var(--text-secondary); font-size: 0.9rem; margin-top: 0.4rem; }

/* ── Status pill ── */
.pill {
    display: inline-flex; align-items: center; gap: 6px;
    padding: 4px 12px; border-radius: 99px; font-size: 0.8rem; font-weight: 500;
}
.pill-idle    { background: rgba(148,163,184,0.12); color: var(--text-secondary); }
.pill-running { background: rgba(124,106,247,0.18); color: var(--accent-bright); }
.pill-done    { background: rgba(34,211,168,0.15);  color: var(--success); }
.pill-error   { background: rgba(248,113,113,0.15); color: var(--danger); }

/* ── Metric cards ── */
.metric-grid { display: flex; gap: 1rem; flex-wrap: wrap; margin-top: 1rem; }
.metric-card {
    background: var(--bg-secondary);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1rem 1.4rem;
    flex: 1; min-width: 140px;
}
.metric-label { color: var(--text-secondary); font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.5px; }
.metric-value { font-size: 1.5rem; font-weight: 700; margin-top: 4px; }

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, var(--accent) 0%, #5b4fcf 100%) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.55rem 1.4rem !important;
    font-size: 0.95rem !important;
    transition: opacity 0.2s, transform 0.15s !important;
    box-shadow: 0 4px 18px var(--accent-glow) !important;
}
.stButton > button:hover {
    opacity: 0.9 !important; transform: translateY(-1px) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ── Inputs ── */
.stTextInput > div > div > input,
.stTextArea textarea,
.stNumberInput input,
.stSelectbox > div > div {
    background: var(--bg-secondary) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text-primary) !important;
}
.stTextInput > div > div > input:focus,
.stTextArea textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px var(--accent-glow) !important;
}

/* ── Code / JSON blocks ── */
.stCodeBlock { border-radius: 10px !important; }

/* ── Dividers ── */
hr { border-color: var(--border) !important; }

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: var(--bg-secondary) !important;
    border-radius: 10px !important;
    padding: 4px !important;
    gap: 4px !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px !important;
    color: var(--text-secondary) !important;
    font-weight: 500 !important;
}
.stTabs [aria-selected="true"] {
    background: var(--accent) !important;
    color: #fff !important;
}

/* ── Progress bar ── */
.stProgress > div > div > div { background: var(--accent) !important; }

/* scrollbar */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg-primary); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 4px; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  Constants
# ─────────────────────────────────────────────
BASE_URL = "http://localhost:8000"

PIPELINE_STEPS = [
    {
        "num": 1,
        "icon": "🔍",
        "title": "Script Generation",
        "desc": "5 CrewAI agents research the web, scrape articles, write a podcast script, and review it.",
        "endpoint": "create-script",
        "session_key": "script_done",
    },
    {
        "num": 2,
        "icon": "🔊",
        "title": "Audio Generation",
        "desc": "Microsoft Edge TTS converts the dialogue into per-line audio, then merges to one MP3.",
        "endpoint": "generate-audio",
        "session_key": "audio_done",
    },
    {
        "num": 3,
        "icon": "🎬",
        "title": "Video Generation",
        "desc": "Flux.1 generates one image per dialogue line. MoviePy applies tone-based effects and exports MP4.",
        "endpoint": "generate-video",
        "session_key": "video_done",
    },
    {
        "num": 4,
        "icon": "📤",
        "title": "YouTube Upload",
        "desc": "Uploads the video privately to YouTube with the AI-generated title, description, and tags.",
        "endpoint": "upload-youtube",
        "session_key": "upload_done",
    },
]

# ─────────────────────────────────────────────
#  Session state defaults
# ─────────────────────────────────────────────
DEFAULTS = {
    "script_done":    False,
    "audio_done":     False,
    "video_done":     False,
    "upload_done":    False,
    "script_result":  None,
    "upload_url":     None,
    "error_msg":      None,
    "active_step":    None,
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─────────────────────────────────────────────
#  Helpers
# ─────────────────────────────────────────────
def pill_html(label: str, kind: str) -> str:
    icons = {"idle": "⚪", "running": "🔄", "done": "✅", "error": "❌"}
    return f'<span class="pill pill-{kind}">{icons[kind]} {label}</span>'

def step_status(key: str) -> tuple[str, str]:
    if st.session_state.active_step == key:
        return "running", "Running…"
    if st.session_state[key]:
        return "done", "Completed"
    return "idle", "Not started"

def post_api(endpoint: str, params: dict | None = None, timeout: int = 600):
    try:
        with httpx.Client(timeout=timeout) as client:
            r = client.post(f"{BASE_URL}/{endpoint}", params=params)
        r.raise_for_status()
        return r
    except httpx.ConnectError:
        st.session_state.error_msg = (
            "❌ Cannot reach the FastAPI server at `localhost:8000`. "
            "Make sure you ran `uvicorn main:app --reload` inside `src/`."
        )
        return None
    except httpx.HTTPStatusError as e:
        st.session_state.error_msg = f"❌ API error {e.response.status_code}: {e.response.text}"
        return None
    except Exception as e:
        st.session_state.error_msg = f"❌ Unexpected error: {e}"
        return None

def reset_pipeline():
    for k, v in DEFAULTS.items():
        st.session_state[k] = v

# ─────────────────────────────────────────────
#  Sidebar
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Pipeline Settings")
    st.markdown("---")

    topic = st.text_input(
        "🎯 Topic",
        value="The impact of large language models on software engineering",
        help="The subject of your podcast episode.",
    )
    websites_list = st.text_area(
        "🌐 Preferred Source Websites",
        value="arxiv.org, towardsdatascience.com, openai.com",
        height=80,
        help="Comma-separated list of preferred websites to research from.",
    )
    language = st.selectbox(
        "🌍 Language",
        ["English", "Arabic", "French", "Spanish", "German", "Italian", "Portuguese"],
        help="Language for the generated search queries.",
    )

    st.markdown("---")
    st.markdown("### 🎙️ Podcast Hosts")
    col1, col2 = st.columns(2)
    host_1_name = col1.text_input("Host 1", value="Alex")
    host_2_name = col2.text_input("Host 2", value="Sara")

    target_duration = st.slider("⏱️ Target Duration (min)", 2, 20, 5)
    target_word_count = st.number_input("📝 Target Word Count", min_value=200, max_value=5000, value=800, step=100)
    tone = st.selectbox(
        "🎨 Tone",
        ["informative and professional", "casual and conversational", "educational", "entertaining", "debate-style"],
    )

    st.markdown("---")
    st.markdown("### 🔗 Backend URL")
    backend_url_input = st.text_input("FastAPI base URL", value=BASE_URL)
    BASE_URL = backend_url_input.rstrip("/")

    st.markdown("---")
    if st.button("🔄 Reset Pipeline", use_container_width=True):
        reset_pipeline()
        st.rerun()

    st.markdown("---")
    st.markdown(
        '<p style="color:#64748b;font-size:0.78rem;text-align:center;">'
        'Content Creation Agent · Built with CrewAI + FastAPI</p>',
        unsafe_allow_html=True,
    )

# ─────────────────────────────────────────────
#  Main content
# ─────────────────────────────────────────────
# Hero
st.markdown("""
<div class="hero">
  <h1>🎙️ Content Creation Agent</h1>
  <p>Turn any topic into a fully produced, YouTube-ready podcast video — powered by multi-agent AI.</p>
</div>
""", unsafe_allow_html=True)

# Pipeline overview metrics
done_count = sum([
    st.session_state.script_done,
    st.session_state.audio_done,
    st.session_state.video_done,
    st.session_state.upload_done,
])
st.markdown(f"""
<div class="metric-grid">
  <div class="metric-card">
    <div class="metric-label">Steps Completed</div>
    <div class="metric-value" style="color:{'#22d3a8' if done_count == 4 else '#a78bfa'};">{done_count} / 4</div>
  </div>
  <div class="metric-card">
    <div class="metric-label">Topic</div>
    <div class="metric-value" style="font-size:0.95rem;margin-top:8px;">{topic[:40]}{'…' if len(topic)>40 else ''}</div>
  </div>
  <div class="metric-card">
    <div class="metric-label">Hosts</div>
    <div class="metric-value" style="font-size:1.1rem;margin-top:6px;">{host_1_name} & {host_2_name}</div>
  </div>
  <div class="metric-card">
    <div class="metric-label">Duration Target</div>
    <div class="metric-value">{target_duration} min</div>
  </div>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Global progress bar
progress_val = done_count / 4
st.progress(progress_val, text=f"Pipeline progress: {done_count}/4 steps done")

st.markdown("---")

# ─────────────────────────────────────────────
#  Tabs
# ─────────────────────────────────────────────
tab_run, tab_results, tab_about = st.tabs(["🚀 Run Pipeline", "📊 Results", "ℹ️ About"])

# ─── Tab 1: Run Pipeline ──────────────────────────────────────────────────────
with tab_run:

    # Error display
    if st.session_state.error_msg:
        st.error(st.session_state.error_msg)
        if st.button("Clear error"):
            st.session_state.error_msg = None
            st.rerun()

    for step in PIPELINE_STEPS:
        key      = step["session_key"]
        endpoint = step["endpoint"]
        status, label = step_status(key)

        with st.container():
            st.markdown(f"""
            <div class="step-card">
              <span class="step-badge">{step['num']}</span>
              <span class="step-title">{step['icon']} {step['title']}</span>
              {pill_html(label, status)}
              <div class="step-desc">{step['desc']}</div>
            </div>
            """, unsafe_allow_html=True)

            # Action button
            btn_label = f"▶ Run Step {step['num']}"
            if status == "done":
                btn_label = f"✅ Step {step['num']} done — Re-run?"
            elif status == "running":
                btn_label = "⏳ Running…"

            prev_done = True
            if step["num"] > 1:
                prev_key = PIPELINE_STEPS[step["num"] - 2]["session_key"]
                prev_done = st.session_state[prev_key]

            col_btn, col_hint = st.columns([1, 3])
            with col_btn:
                disabled = (status == "running") or (not prev_done and step["num"] > 1)
                clicked = st.button(
                    btn_label,
                    key=f"btn_{key}",
                    disabled=disabled,
                    use_container_width=True,
                )
            with col_hint:
                if not prev_done and step["num"] > 1:
                    prev_title = PIPELINE_STEPS[step["num"] - 2]["title"]
                    st.caption(f"⚠️ Complete **{prev_title}** first.")

            if clicked:
                st.session_state.error_msg = None
                st.session_state.active_step = key
                st.rerun()

    # ── Actually execute the active step ──────────────────────────────────────
    if st.session_state.active_step:
        active_key = st.session_state.active_step
        step_info = next(s for s in PIPELINE_STEPS if s["session_key"] == active_key)

        with st.spinner(f"⏳ Running **{step_info['title']}** — this may take several minutes…"):
            # Build params for create-script only
            params = None
            if active_key == "script_done":
                params = {
                    "topic":                   topic,
                    "websites_list":           websites_list,
                    "language":                language,
                    "target_word_count":       target_word_count,
                    "tone":                    tone,
                    "host_1_name":             host_1_name,
                    "host_2_name":             host_2_name,
                    "target_duration_minutes": target_duration,
                }

            response = post_api(step_info["endpoint"], params=params)

        st.session_state.active_step = None

        if response is not None:
            st.session_state[active_key] = True
            st.success(f"✅ **{step_info['title']}** completed!")

            # Store extra data
            if active_key == "script_done":
                try:
                    st.session_state.script_result = response.json()
                except Exception:
                    st.session_state.script_result = {"raw": response.text}

            if active_key == "upload_done":
                try:
                    st.session_state.upload_url = response.json().get("youtube_url")
                except Exception:
                    pass
        else:
            st.rerun()

        st.rerun()

    # ── Run all steps sequentially ────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### ⚡ One-Click Full Pipeline")
    st.caption("Runs all 4 steps in sequence. Grab a coffee — this will take a while! ☕")

    if st.button("🚀 Run Full Pipeline", use_container_width=True):
        st.session_state.error_msg = None
        progress_bar = st.progress(0, text="Starting pipeline…")

        for i, step in enumerate(PIPELINE_STEPS):
            key      = step["session_key"]
            endpoint = step["endpoint"]
            progress_bar.progress((i) / 4, text=f"Running Step {step['num']}: {step['title']}…")

            params = None
            if key == "script_done":
                params = {
                    "topic":                   topic,
                    "websites_list":           websites_list,
                    "language":                language,
                    "target_word_count":       target_word_count,
                    "tone":                    tone,
                    "host_1_name":             host_1_name,
                    "host_2_name":             host_2_name,
                    "target_duration_minutes": target_duration,
                }

            with st.spinner(f"Step {step['num']}/{len(PIPELINE_STEPS)}: {step['title']}…"):
                response = post_api(endpoint, params=params)

            if response is None:
                st.error(f"Pipeline stopped at Step {step['num']}.")
                break

            st.session_state[key] = True
            if key == "script_done":
                try:
                    st.session_state.script_result = response.json()
                except Exception:
                    pass
            if key == "upload_done":
                try:
                    st.session_state.upload_url = response.json().get("youtube_url")
                except Exception:
                    pass

            progress_bar.progress((i + 1) / 4, text=f"✅ Step {step['num']} done.")
            time.sleep(0.3)

        if all(st.session_state[s["session_key"]] for s in PIPELINE_STEPS):
            st.balloons()
            st.success("🎉 Full pipeline completed! Check the Results tab.")

        st.rerun()

# ─── Tab 2: Results ───────────────────────────────────────────────────────────
with tab_results:

    # ── Upload URL ────────────────────────────────────────────────────────────
    if st.session_state.upload_url:
        st.markdown("### 🎉 Video Published!")
        st.markdown(f"""
        <div style="background:rgba(34,211,168,0.1);border:1px solid rgba(34,211,168,0.3);
                    border-radius:12px;padding:1.2rem;">
          <div style="font-size:1rem;color:#22d3a8;font-weight:600;margin-bottom:0.4rem;">
            ✅ YouTube URL
          </div>
          <a href="{st.session_state.upload_url}" target="_blank"
             style="color:#a78bfa;font-size:1.05rem;word-break:break-all;">
            {st.session_state.upload_url}
          </a>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

    # ── Podcast Script JSON ───────────────────────────────────────────────────
    if st.session_state.script_result:
        st.markdown("### 📄 Podcast Script & YouTube Metadata")
        data = st.session_state.script_result

        # Try to render structured view
        if isinstance(data, dict):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### 📺 YouTube Metadata")
                yt_title = data.get("youtube_title", "—")
                yt_desc  = data.get("youtube_description", "—")
                yt_tags  = data.get("youtube_tags", [])
                st.markdown(f"**Title:** {yt_title}")
                st.markdown(f"**Description:**")
                st.text_area("", value=yt_desc, height=120, key="yt_desc_display", disabled=True)
                if yt_tags:
                    st.markdown("**Tags:** " + " · ".join([f"`{t}`" for t in yt_tags]))

            with col2:
                st.markdown("#### 🎙️ Script Overview")
                h1 = data.get("host_1_name", "Host 1")
                h2 = data.get("host_2_name", "Host 2")
                dur = data.get("estimated_duration_minutes", "?")
                dialogue = data.get("dialogue", [])
                st.markdown(f"**Hosts:** {h1} & {h2}")
                st.markdown(f"**Estimated Duration:** {dur} minutes")
                st.markdown(f"**Dialogue Lines:** {len(dialogue)}")

            if dialogue:
                st.markdown("#### 💬 Dialogue Preview")
                for i, line in enumerate(dialogue[:10]):
                    speaker = line.get("speaker", "?")
                    text    = line.get("text", "")
                    tone_l  = line.get("tone", "")
                    color   = "#a78bfa" if speaker == data.get("host_1_name") else "#22d3a8"
                    st.markdown(
                        f'<div style="border-left:3px solid {color};padding:0.5rem 0.8rem;'
                        f'margin-bottom:0.4rem;border-radius:0 6px 6px 0;background:rgba(255,255,255,0.03);">'
                        f'<span style="color:{color};font-weight:600;">{speaker}</span>'
                        f'<span style="color:#64748b;font-size:0.75rem;margin-left:0.5rem;">[{tone_l}]</span><br>'
                        f'{text}'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                if len(dialogue) > 10:
                    st.caption(f"… and {len(dialogue) - 10} more lines.")

        # Raw JSON expander
        with st.expander("📋 Raw JSON"):
            st.json(data)

    elif not st.session_state.script_done:
        st.info("ℹ️ Run the pipeline to see results here.")

    # ── Step output files ─────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 📁 Output Files")
    st.caption("These files are generated inside the `output_dir` configured in your `.env`.")

    output_files = [
        ("step_1_suggested_search_queries.json", "Agent 1 — search queries"),
        ("step_2_search_results.json",           "Agent 2 — filtered search results"),
        ("step_3_scraped_articles.json",          "Agent 3 — scraped article content"),
        ("step_4_podcast_script.json",            "Agent 4 — podcast script + YouTube metadata"),
        ("step_5_podcast_review.json",            "Agent 5 — quality review scores"),
        ("final_audio.mp3",                       "Merged podcast audio"),
        ("podcast_video.mp4",                     "Final compiled video"),
    ]

    for fname, desc in output_files:
        icon = "✅" if st.session_state.script_done else "⬜"
        st.markdown(f"- {icon} `{fname}` — *{desc}*")

# ─── Tab 3: About ─────────────────────────────────────────────────────────────
with tab_about:
    st.markdown("## 🤖 How it works")

    st.markdown("""
    This application orchestrates a **5-agent CrewAI pipeline** followed by a **3-stage post-processing pipeline**
    to produce a complete YouTube podcast video from a single topic input.
    """)

    st.markdown("### 🧩 Agent Pipeline")

    agents_data = [
        ("1", "Search Query Generator", "owl-alpha", "Generates targeted, multi-angle search queries"),
        ("2", "Web Search Agent",        "LLaMA 3.1 8B", "Executes queries via Serper, filters by relevance score"),
        ("3", "Web Scraping Agent",      "LLaMA 3.1 8B", "Scrapes full article text, removes boilerplate"),
        ("4", "Podcast Script Writer",   "owl-alpha", "Writes two-host dialogue + YouTube metadata"),
        ("5", "Podcast Reviewer",        "NVIDIA Nemotron 9B", "Reviews script quality, can delegate revisions"),
    ]

    for num, role, model, desc in agents_data:
        st.markdown(f"""
        <div class="step-card" style="margin-bottom:0.6rem;">
          <span class="step-badge">{num}</span>
          <span class="step-title">{role}</span>
          <span class="pill pill-idle" style="margin-left:0.5rem;">{model}</span>
          <div class="step-desc">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### 🎬 Post-Processing")
    st.markdown("""
    | Step | What happens |
    |------|-------------|
    | 🔊 **Text-to-Speech** | Microsoft Edge TTS generates one MP3 per dialogue line using neural voices |
    | 🖼️ **Image Generation** | Flux.1-schnell (via HuggingFace) generates one AI image per dialogue line |
    | 🎞️ **Video Compilation** | MoviePy applies tone-based Ken Burns effects, adds speaker + text overlays, exports MP4 |
    | 📤 **YouTube Upload** | Video uploaded privately via YouTube Data API v3 using OAuth2 |
    """)

    st.markdown("### 🎨 Tone-Based Video Effects")
    st.markdown("""
    | Tone | Effect |
    |------|--------|
    | `curious` | Slow zoom-in |
    | `explanatory` | Pan left-to-right |
    | `enthusiastic` | Fast zoom-in + fade-in |
    | `thoughtful` | Zoom-out |
    | `humorous` | Handheld camera shake |
    """)

    st.markdown("### 🔑 Required API Keys")
    st.markdown("""
    | Key | Used for |
    |-----|----------|
    | `OPENROUTER_API_KEY` | All 3 LLMs (owl-alpha, LLaMA, NVIDIA) |
    | `SERPER_API_KEY` | Google search via Serper |
    | `HUGGINGFACE_API_KEY` | Flux.1 image generation |
    | Google OAuth2 | YouTube upload |
    """)

    st.markdown("---")
    st.markdown(
        '<p style="color:#64748b;text-align:center;font-size:0.82rem;">'
        'Content Creation Agent · Built with CrewAI, FastAPI, edge-tts, Flux.1, MoviePy & Streamlit</p>',
        unsafe_allow_html=True,
    )
