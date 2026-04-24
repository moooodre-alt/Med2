import streamlit as st
import google.generativeai as genai
import os
import random
import time

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Medical Akinator – Baṭīna AI",
    page_icon="🩺",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=DM+Sans:wght@300;400;500&display=swap');

:root {
  --navy:  #1E3A8A;
  --sky:   #0EA5E9;
  --glow:  rgba(14,165,233,0.25);
  --card:  rgba(255,255,255,0.04);
  --text:  #E0EEFF;
  --muted: #7EA8C4;
}

html, body, [data-testid="stAppViewContainer"] {
  background: radial-gradient(ellipse 120% 80% at 50% -10%,
              rgba(14,165,233,0.18) 0%, transparent 60%),
              linear-gradient(160deg, #06111F 0%, #0B1E3A 50%, #060E1C 100%) !important;
  color: var(--text) !important;
  font-family: 'DM Sans', sans-serif !important;
}

[data-testid="stHeader"], header { display: none !important; }
[data-testid="stSidebar"] { display: none !important; }

h1, h2, h3 {
  font-family: 'Cinzel', serif !important;
  letter-spacing: .06em;
}

/* ── Logo / title block ── */
.hero {
  text-align: center;
  padding: 2rem 0 1.2rem;
}
.hero-title {
  font-family: 'Cinzel', serif;
  font-size: clamp(1.9rem, 5vw, 2.8rem);
  font-weight: 700;
  background: linear-gradient(120deg, #E0EEFF 20%, var(--sky) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin: 0;
  line-height: 1.2;
}
.hero-sub {
  color: var(--muted);
  font-size: .95rem;
  margin-top: .4rem;
  letter-spacing: .08em;
}

/* ── Glass card ── */
.glass {
  background: var(--card);
  border: 1px solid rgba(14,165,233,0.18);
  border-radius: 18px;
  padding: 1.4rem 1.6rem;
  margin: .8rem 0;
  backdrop-filter: blur(12px);
}

/* ── Timer bar ── */
.timer-wrap { margin: .6rem 0 1.2rem; }
.timer-label {
  font-size: .78rem;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: .12em;
  margin-bottom: .3rem;
}
.timer-bar-bg {
  background: rgba(255,255,255,0.07);
  border-radius: 99px;
  height: 8px;
  overflow: hidden;
}
.timer-bar-fill {
  height: 100%;
  border-radius: 99px;
  transition: width .9s linear, background .9s;
}

/* ── Chat bubble ── */
.bubble-user {
  display: flex;
  justify-content: flex-end;
  margin: .5rem 0;
}
.bubble-user span {
  background: linear-gradient(135deg, var(--navy), #2a52c4);
  border-radius: 18px 18px 4px 18px;
  padding: .55rem 1rem;
  max-width: 78%;
  font-size: .93rem;
  line-height: 1.45;
  box-shadow: 0 4px 18px rgba(30,58,138,.4);
}

.bubble-ai {
  display: flex;
  align-items: flex-end;
  gap: .6rem;
  margin: .5rem 0;
}
.bubble-ai .avatar {
  width: 34px; height: 34px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--sky), var(--navy));
  display: flex; align-items: center; justify-content: center;
  font-size: 1rem; flex-shrink: 0;
}
.bubble-ai span {
  background: rgba(14,165,233,0.12);
  border: 1px solid rgba(14,165,233,0.22);
  border-radius: 18px 18px 18px 4px;
  padding: .55rem 1rem;
  max-width: 78%;
  font-size: .93rem;
  line-height: 1.45;
}

/* ── Buttons ── */
div[data-testid="stButton"] > button {
  background: linear-gradient(135deg, var(--navy) 0%, #1a52b8 100%) !important;
  color: white !important;
  border: 1px solid rgba(14,165,233,0.4) !important;
  border-radius: 12px !important;
  padding: .55rem 1.4rem !important;
  font-family: 'DM Sans', sans-serif !important;
  font-weight: 500 !important;
  letter-spacing: .04em !important;
  transition: all .2s !important;
  box-shadow: 0 4px 20px rgba(14,165,233,0.15) !important;
}
div[data-testid="stButton"] > button:hover {
  background: linear-gradient(135deg, #0EA5E9 0%, var(--navy) 100%) !important;
  box-shadow: 0 6px 28px rgba(14,165,233,0.35) !important;
  transform: translateY(-1px) !important;
}
div[data-testid="stButton"] > button[kind="primary"] {
  background: linear-gradient(135deg, var(--sky) 0%, #0284c7 100%) !important;
}

/* ── Input ── */
div[data-testid="stTextInput"] input {
  background: rgba(255,255,255,0.06) !important;
  border: 1px solid rgba(14,165,233,0.3) !important;
  border-radius: 12px !important;
  color: var(--text) !important;
  font-family: 'DM Sans', sans-serif !important;
  padding: .6rem 1rem !important;
}
div[data-testid="stTextInput"] input:focus {
  border-color: var(--sky) !important;
  box-shadow: 0 0 0 3px rgba(14,165,233,0.18) !important;
}

/* ── Divider ── */
hr { border-color: rgba(14,165,233,0.15) !important; margin: 1rem 0 !important; }

/* ── Badge ── */
.badge {
  display: inline-block;
  background: rgba(14,165,233,0.15);
  border: 1px solid rgba(14,165,233,0.3);
  border-radius: 99px;
  padding: .18rem .75rem;
  font-size: .78rem;
  color: var(--sky);
  letter-spacing: .08em;
  text-transform: uppercase;
}

/* ── Result card ── */
.result-correct {
  text-align: center;
  padding: 1.6rem;
  background: linear-gradient(135deg, rgba(16,185,129,0.12), rgba(14,165,233,0.08));
  border: 1px solid rgba(16,185,129,0.3);
  border-radius: 18px;
}
.result-wrong {
  text-align: center;
  padding: 1.6rem;
  background: linear-gradient(135deg, rgba(239,68,68,0.10), rgba(30,58,138,0.08));
  border: 1px solid rgba(239,68,68,0.25);
  border-radius: 18px;
}
</style>
""", unsafe_allow_html=True)

# ── Internal medicine disease pool ──────────────────────────────────────────
DISEASES = [
    "Myocardial Infarction (Heart Attack)",
    "Pulmonary Embolism",
    "Community-Acquired Pneumonia",
    "Type 2 Diabetes Mellitus",
    "Systemic Lupus Erythematosus (SLE)",
    "Liver Cirrhosis",
    "Inflammatory Bowel Disease (Crohn's)",
    "Peptic Ulcer Disease",
    "Chronic Kidney Disease",
    "Hypertensive Emergency",
    "Hyperthyroidism (Graves' Disease)",
    "Hypothyroidism (Hashimoto's)",
    "Deep Vein Thrombosis (DVT)",
    "Congestive Heart Failure",
    "Atrial Fibrillation",
    "Bacterial Endocarditis",
    "Meningitis (Bacterial)",
    "Diabetic Ketoacidosis (DKA)",
    "Addison's Disease",
    "Sarcoidosis",
]

GAME_DURATION = 180  # seconds

# ── Session state init ───────────────────────────────────────────────────────
def init_state():
    defaults = {
        "phase": "start",          # start | playing | result
        "disease": None,
        "history": [],             # list of {"role": "user"|"ai", "text": str}
        "start_time": None,
        "question_count": 0,
        "guess_submitted": False,
        "guess_text": "",
        "time_up": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ── Gemini client ────────────────────────────────────────────────────────────
@st.cache_resource
def get_model():
    api_key = st.secrets.get("GOOGLE_API_KEY") or os.environ.get("GOOGLE_API_KEY", "")
    genai.configure(api_key=api_key)
    return genai.GenerativeModel("gemini-1.5-flash")

model = get_model()

# ── AI responder ─────────────────────────────────────────────────────────────
def ai_answer(question: str, disease: str) -> str:
    prompt = f"""You are playing a medical guessing game. You have secretly chosen the disease: "{disease}".
The user will ask yes/no questions about clinical features, symptoms, signs, labs, demographics, pathophysiology, or treatment.
Rules:
- Answer ONLY with one of: "نعم ✓" | "لا ✗" | "ربما / أحياناً ◈"
- Never reveal the disease name.
- Be medically accurate.
- Do not add any explanation unless the answer is "ربما".

User question: {question}"""
    response = model.generate_content(
        prompt,
        generation_config=genai.GenerationConfig(max_output_tokens=60, temperature=0.1),
    )
    return response.text.strip()

def ai_judge_guess(guess: str, disease: str) -> bool:
    prompt = f"""You are a medical expert judge. Determine if the user's guess matches the target disease.
Be lenient with synonyms, abbreviations, and partial names.
Respond ONLY with: CORRECT or WRONG

Target: {disease}
Guess: {guess}"""
    response = model.generate_content(
        prompt,
        generation_config=genai.GenerationConfig(max_output_tokens=10, temperature=0.0),
    )
    return "CORRECT" in response.text.upper()

# ── Timer helpers ────────────────────────────────────────────────────────────
def elapsed() -> float:
    if st.session_state.start_time is None:
        return 0
    return time.time() - st.session_state.start_time

def remaining() -> float:
    return max(0, GAME_DURATION - elapsed())

def fmt_time(sec: float) -> str:
    sec = int(sec)
    return f"{sec // 60}:{sec % 60:02d}"

# ════════════════════════════════════════════════════════════════════════════
# PHASE: START
# ════════════════════════════════════════════════════════════════════════════
if st.session_state.phase == "start":
    st.markdown("""
    <div class="hero">
      <div style="font-size:3.2rem;margin-bottom:.4rem">🩺</div>
      <p class="hero-title">Medical Akinator</p>
      <p class="hero-sub">الذكاء الاصطناعي الطبي · نظام الباطنية</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="glass">
      <p style="margin:0;line-height:1.8;color:#B8D4EF;">
        اخترت <strong style="color:#0EA5E9;">مرضاً باطنياً سرياً</strong>.<br>
        اسأل الذكاء الاصطناعي أسئلة ويُجيب بـ <strong>نعم</strong> أو <strong>لا</strong> فقط.<br>
        لديك <strong style="color:#0EA5E9;">3 دقائق</strong> لتخمين المرض!<br><br>
        <span class="badge">20 مرضاً من الباطنية</span>
      </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🎮  ابدأ اللعبة", use_container_width=True):
            st.session_state.disease = random.choice(DISEASES)
            st.session_state.history = []
            st.session_state.start_time = time.time()
            st.session_state.question_count = 0
            st.session_state.guess_submitted = False
            st.session_state.guess_text = ""
            st.session_state.time_up = False
            st.session_state.phase = "playing"
            st.rerun()

# ════════════════════════════════════════════════════════════════════════════
# PHASE: PLAYING
# ════════════════════════════════════════════════════════════════════════════
elif st.session_state.phase == "playing":

    # ── Header ──
    st.markdown("""
    <div class="hero" style="padding-bottom:.4rem">
      <p class="hero-title" style="font-size:1.7rem">🩺 Medical Akinator</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Timer ──
    rem = remaining()
    pct = rem / GAME_DURATION * 100
    color = "#0EA5E9" if pct > 40 else "#F59E0B" if pct > 15 else "#EF4444"

    st.markdown(f"""
    <div class="timer-wrap">
      <div class="timer-label">⏱ الوقت المتبقي: {fmt_time(rem)}</div>
      <div class="timer-bar-bg">
        <div class="timer-bar-fill" style="width:{pct}%;background:{color};"></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    if rem <= 0:
        st.session_state.time_up = True
        st.session_state.phase = "result"
        st.rerun()

    # ── Chat history ──
    for msg in st.session_state.history:
        if msg["role"] == "user":
            st.markdown(f"""
            <div class="bubble-user"><span>❓ {msg['text']}</span></div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="bubble-ai">
              <div class="avatar">🤖</div>
              <span>{msg['text']}</span>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)

    # ── Question input ──
    with st.container():
        q_col, btn_col = st.columns([5, 1])
        with q_col:
            question = st.text_input(
                "سؤالك",
                placeholder="مثال: هل المرض يصيب الرجال أكثر؟",
                label_visibility="collapsed",
                key="q_input",
            )
        with btn_col:
            ask_btn = st.button("سل", use_container_width=True)

    if ask_btn and question.strip():
        with st.spinner(""):
            answer = ai_answer(question.strip(), st.session_state.disease)
        st.session_state.history.append({"role": "user", "text": question.strip()})
        st.session_state.history.append({"role": "ai", "text": answer})
        st.session_state.question_count += 1
        st.rerun()

    st.markdown("<hr>", unsafe_allow_html=True)

    # ── Guess section ──
    st.markdown("<p style='color:var(--muted);font-size:.85rem;letter-spacing:.08em;text-transform:uppercase;margin-bottom:.5rem'>هل عرفت المرض؟</p>", unsafe_allow_html=True)
    g_col, gb_col = st.columns([5, 1])
    with g_col:
        guess = st.text_input(
            "تخمينك",
            placeholder="اكتب اسم المرض...",
            label_visibility="collapsed",
            key="g_input",
        )
    with gb_col:
        guess_btn = st.button("خمّن", use_container_width=True)

    if guess_btn and guess.strip():
        correct = ai_judge_guess(guess.strip(), st.session_state.disease)
        st.session_state.guess_text = guess.strip()
        st.session_state.guess_submitted = True
        st.session_state.correct = correct
        st.session_state.phase = "result"
        st.rerun()

    # ── Stats footer ──
    st.markdown(f"""
    <p style="text-align:center;color:var(--muted);font-size:.78rem;margin-top:1rem">
      عدد الأسئلة: <strong style="color:#0EA5E9">{st.session_state.question_count}</strong>
    </p>
    """, unsafe_allow_html=True)

    # Auto-refresh every second for the timer
    time.sleep(1)
    st.rerun()

# ════════════════════════════════════════════════════════════════════════════
# PHASE: RESULT
# ════════════════════════════════════════════════════════════════════════════
elif st.session_state.phase == "result":

    st.markdown("""
    <div class="hero">
      <p class="hero-title" style="font-size:1.7rem">🩺 النتيجة</p>
    </div>
    """, unsafe_allow_html=True)

    disease_reveal = st.session_state.disease

    if st.session_state.time_up:
        st.markdown(f"""
        <div class="result-wrong">
          <div style="font-size:2.6rem">⏰</div>
          <h2 style="color:#F87171;margin:.4rem 0">انتهى الوقت!</h2>
          <p style="color:#B8D4EF;margin:0">المرض السري كان:</p>
          <p style="font-size:1.4rem;color:#0EA5E9;font-family:'Cinzel',serif;margin:.4rem 0">
            {disease_reveal}
          </p>
        </div>
        """, unsafe_allow_html=True)

    elif st.session_state.get("correct"):
        st.markdown(f"""
        <div class="result-correct">
          <div style="font-size:2.6rem">🎉</div>
          <h2 style="color:#34D399;margin:.4rem 0">أحسنت! إجابة صحيحة</h2>
          <p style="color:#B8D4EF;margin:0">المرض كان:</p>
          <p style="font-size:1.4rem;color:#0EA5E9;font-family:'Cinzel',serif;margin:.4rem 0">
            {disease_reveal}
          </p>
          <p style="color:var(--muted);font-size:.85rem">
            عدد الأسئلة: {st.session_state.question_count}
          </p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="result-wrong">
          <div style="font-size:2.6rem">❌</div>
          <h2 style="color:#F87171;margin:.4rem 0">للأسف، إجابة خاطئة</h2>
          <p style="color:#B8D4EF;margin:0">تخمينك: <em>{st.session_state.guess_text}</em></p>
          <p style="color:#B8D4EF;margin:.4rem 0">المرض الصحيح كان:</p>
          <p style="font-size:1.4rem;color:#0EA5E9;font-family:'Cinzel',serif;margin:.4rem 0">
            {disease_reveal}
          </p>
        </div>
        """, unsafe_allow_html=True)

    # ── History recap ──
    if st.session_state.history:
        with st.expander("📋 سجل المحادثة"):
            for msg in st.session_state.history:
                if msg["role"] == "user":
                    st.markdown(f"**سؤال:** {msg['text']}")
                else:
                    st.markdown(f"**الذكاء:** {msg['text']}")
                st.markdown("---")

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🔄  العب مجدداً", use_container_width=True):
            for key in ["phase","disease","history","start_time","question_count",
                        "guess_submitted","guess_text","time_up","correct"]:
                if key in st.session_state:
                    del st.session_state[key]
            init_state()
            st.rerun()
