"""Memory Thief - Streamlit UI."""
import time
import streamlit as st
from game_logic import OBJECTS, MAX_LIVES, new_round, settings_for_level

st.set_page_config(page_title="Memory Thief", page_icon="🕵️", layout="centered")


# ---------- state ----------
def reset_game():
    st.session_state.level = 1
    st.session_state.score = 0
    st.session_state.lives = MAX_LIVES
    st.session_state.best = st.session_state.get("best", 0)
    st.session_state.round = None
    st.session_state.message = ""
    st.session_state.phase = "start"


if "phase" not in st.session_state:
    reset_game()


def start_round():
    st.session_state.round = new_round(st.session_state.level)
    st.session_state.phase = "memorize"


def handle_guess(choice: str):
    rnd = st.session_state.round
    level = st.session_state.level
    if choice == rnd["missing"]:
        st.session_state.score += 10 * level
        st.session_state.best = max(st.session_state.best, st.session_state.score)
        st.session_state.message = f"✅ Correct! The thief stole the {OBJECTS[rnd['missing']]} {rnd['missing']}."
        st.session_state.level += 1
        st.session_state.phase = "result_ok"
    else:
        st.session_state.lives -= 1
        st.session_state.message = (
            f"❌ Wrong! The thief actually stole the {OBJECTS[rnd['missing']]} {rnd['missing']}."
        )
        st.session_state.phase = "game_over" if st.session_state.lives <= 0 else "result_bad"


# ---------- helpers ----------
def show_objects(names):
    cols = st.columns(len(names))
    for col, name in zip(cols, names):
        col.markdown(
            f"<div style='font-size:56px;text-align:center'>{OBJECTS[name]}</div>"
            f"<div style='text-align:center;font-size:13px'>{name}</div>",
            unsafe_allow_html=True,
        )


def header():
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Level", st.session_state.level)
    c2.metric("Score", st.session_state.score)
    c3.metric("Lives", "❤️" * st.session_state.lives or "💀")
    c4.metric("Best", st.session_state.best)


# ---------- UI ----------
st.title("🕵️ Memory Thief")
phase = st.session_state.phase

if phase == "start":
    st.write(
        "A thief is hiding among your objects! Memorize them before they vanish, "
        "then spot **which object was stolen**. Every level gives you less time "
        "and more objects."
    )
    st.button("▶️ Start Game", on_click=start_round, type="primary")

elif phase == "memorize":
    header()
    rnd = st.session_state.round
    st.subheader("👀 Memorize these objects!")
    show_objects(rnd["objects"])
    bar = st.progress(1.0)
    label = st.empty()
    total, start = rnd["seconds"], time.time()
    while True:
        left = total - (time.time() - start)
        if left <= 0:
            break
        bar.progress(left / total)
        label.markdown(f"⏳ **{left:.1f}s** left")
        time.sleep(0.05)
    st.session_state.phase = "guess"
    st.rerun()

elif phase == "guess":
    header()
    rnd = st.session_state.round
    st.subheader("🫥 One object was stolen!")
    show_objects(rnd["remaining"])
    st.write("**Which object is missing?**")
    cols = st.columns(len(rnd["options"]))
    for col, name in zip(cols, rnd["options"]):
        col.button(f"{OBJECTS[name]}\n{name}", key=f"opt_{name}",
                   on_click=handle_guess, args=(name,), use_container_width=True)

elif phase in ("result_ok", "result_bad"):
    header()
    (st.success if phase == "result_ok" else st.error)(st.session_state.message)
    if phase == "result_ok":
        cfg = settings_for_level(st.session_state.level)
        st.info(f"Next level: {cfg['count']} objects, {cfg['seconds']}s to memorize.")
        st.button("➡️ Next Level", on_click=start_round, type="primary")
    else:
        st.button("🔁 Try Again", on_click=start_round, type="primary")

elif phase == "game_over":
    st.error(st.session_state.message)
    st.header("💀 Game Over")
    st.write(f"You reached **level {st.session_state.level}** with **{st.session_state.score}** points.")
    st.button("🔄 Play Again", on_click=reset_game, type="primary")