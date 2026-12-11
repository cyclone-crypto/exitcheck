"""ExitCheck demo video builder — caption/narration sync by construction.

Why the first cut drifted: seg() ran the on-screen action FIRST and only
then waited the narration duration, so every video segment was
(action time + narration time) while the audio track was narration only.
The offset accumulated segment after segment.

This version locks text to voice:
  * each TTS clip is trimmed of leading/trailing silence, so its first
    sample is (near) the first spoken word;
  * the caption is shown at the segment start and hidden by a JS timer
    exactly when that segment's narration ends;
  * the ACTUAL caption-show timestamp of every segment is recorded, and
    the narration clip is placed at that exact timestamp in the mix —
    even if an action (click + result load) overruns, the next segment
    simply starts later and voice follows text;
  * a magenta marker frame before segment 0 lets us find timeline zero
    in the recorded webm frame-accurately instead of guessing a trim.
"""
import json
import os
import subprocess
import time

from gtts import gTTS
from PIL import Image
from playwright.sync_api import sync_playwright

SEGMENTS = [
    "This is ExitCheck. Before you buy a Solana token, it answers one question: can you sell it back?",
    "No wallet to connect. Just paste a token address, or tap a real example. Let's check BONK.",
    "Green light, one hundred out of one hundred. Over a million dollars sits in its pools, and the oldest pool is years old.",
    "Here is the part that matters. Selling one thousand dollars worth returns about nine hundred ninety dollars. The exit door is wide open.",
    "Now the opposite: a brand-new launchpad token, the kind shared in group chats every day.",
    "Red light. Only a few hundred dollars of liquidity, and the pool is about an hour old.",
    "Try to sell one hundred dollars worth, and you get back roughly sixty-eight. Sell a thousand, and most of it is gone. That is the trap ExitCheck shows you before you buy.",
    "Every verdict explains itself in plain words, including mint and freeze authority, checked live on Solana.",
    "And you can copy a share text, or download a share card, to warn a friend in one tap.",
    "ExitCheck. Powered by CoinGecko onchain data. Check the exit, before you buy.",
]

WORK = os.path.expanduser(os.environ.get("EXITVID_WORK", "~/.cache/exitcheck-video/work"))
GAP = 0.45          # silence between narration segments (caption hidden)
TAIL = 0.9          # hold after last narration
URL = os.environ.get("EXITVID_URL", "http://localhost:8092/")
os.makedirs(WORK, exist_ok=True)


def run(*args):
    subprocess.check_call(args)


def probe_duration(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path]).decode().strip()
    return float(out)


def make_tts():
    """Generate narration, trim silence so clip start == first word."""
    clips, durs = [], []
    for i, text in enumerate(SEGMENTS):
        mp3 = f"{WORK}/seg{i}.mp3"
        wav = f"{WORK}/seg{i}.wav"
        gTTS(text, lang="en", tld="com").save(mp3)
        # Trim leading + trailing silence (reverse trick for the tail),
        # keep 30 ms of headroom so the first consonant is not clipped.
        run("ffmpeg", "-y", "-v", "error", "-i", mp3,
            "-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,"
                   "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,"
                   "aresample=48000",
            "-ac", "1", wav)
        clips.append(wav)
        durs.append(probe_duration(wav))
    print("narration durations", [round(d, 2) for d in durs], "total", round(sum(durs), 2))
    return clips, durs


CURSOR_JS = """
() => {
  const c=document.createElement('div');c.id='cursor';
  c.style.cssText='position:fixed;width:22px;height:22px;border-radius:50%;background:rgba(46,229,157,.9);border:3px solid #fff;z-index:99999;pointer-events:none;transition:left .65s ease,top .65s ease;left:640px;top:300px;box-shadow:0 2px 12px rgba(0,0,0,.5)';
  document.body.appendChild(c);
  const cap=document.createElement('div');cap.id='caption';
  cap.style.cssText='position:fixed;left:50%;transform:translateX(-50%);bottom:26px;max-width:1060px;background:rgba(5,8,20,.92);color:#fff;font:600 25px system-ui;padding:14px 22px;border-radius:14px;z-index:99998;text-align:center;line-height:1.35;opacity:0';
  document.body.appendChild(cap);
  const mk=document.createElement('div');mk.id='syncmarker';
  mk.style.cssText='position:fixed;inset:0;background:#ff00ff;z-index:100000;opacity:0;pointer-events:none';
  document.body.appendChild(mk);
}
"""


def record(durs):
    """Record the demo; return (webm_path, actual caption start times)."""
    starts = []
    with sync_playwright() as p:
        b = p.chromium.launch(
            executable_path=os.path.expanduser(
                "~/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"),
            args=["--no-sandbox"])
        ctx = b.new_context(viewport={"width": 1280, "height": 720},
                            record_video_dir=WORK,
                            record_video_size={"width": 1280, "height": 720})
        pg = ctx.new_page()
        pg.goto(URL)
        pg.wait_for_timeout(1400)
        pg.evaluate(CURSOR_JS)
        pg.wait_for_timeout(300)

        def move(x, y):
            pg.evaluate(f"const c=document.getElementById('cursor');"
                        f"c.style.left='{x}px';c.style.top='{y}px'")
            pg.mouse.move(x, y)

        def scroll_to(sel):
            pg.evaluate(f"document.querySelector('{sel}')"
                        ".scrollIntoView({behavior:'smooth',block:'center'})")
            pg.wait_for_timeout(850)

        def click_chip(n):
            pg.evaluate("window.scrollTo({top:0,behavior:'smooth'})")
            pg.wait_for_timeout(700)
            box = pg.locator(".chip").nth(n).bounding_box()
            move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            pg.wait_for_timeout(700)
            pg.locator(".chip").nth(n).click()
            pg.wait_for_selector("#result", state="visible", timeout=30000)
            pg.wait_for_timeout(600)

        def drift(points, step_ms=1900):
            for x, y in points:
                move(x, y)
                pg.wait_for_timeout(step_ms)

        actions = [
            lambda: drift([(500, 260), (790, 340), (640, 440)]),
            lambda: click_chip(0),
            lambda: drift([(420, 260), (700, 340), (950, 260)], 2100),
            lambda: (scroll_to("#sell"), drift([(350, 420), (900, 420), (640, 480)], 2200)),
            lambda: click_chip(2),
            lambda: drift([(420, 300), (770, 370)], 1900),
            lambda: (scroll_to("#sell"), drift([(350, 420), (640, 420), (920, 420)], 2600)),
            lambda: (scroll_to("#reasons"), drift([(500, 340), (790, 440)], 2200)),
            lambda: (scroll_to("#share"), move(560, 430),
                     pg.wait_for_timeout(900), pg.click("#share"),
                     pg.wait_for_timeout(1500), move(820, 430)),
            lambda: (pg.evaluate("window.scrollTo({top:0,behavior:'smooth'})"),
                     pg.wait_for_timeout(850), drift([(640, 280), (770, 370)], 1700)),
        ]

        # Magenta marker: its last visible frame is timeline zero.
        pg.evaluate("document.getElementById('syncmarker').style.opacity='1'")
        pg.wait_for_timeout(700)
        t0 = time.monotonic()
        pg.evaluate("document.getElementById('syncmarker').style.opacity='0'")

        next_start = 0.25  # first caption/narration 0.25 s in
        for i, text in enumerate(SEGMENTS):
            wait = next_start - (time.monotonic() - t0)
            if wait > 0:
                pg.wait_for_timeout(int(wait * 1000))
            # Show caption; JS timer hides it when narration ends.
            pg.evaluate(
                "([t, ms]) => { const c = document.getElementById('caption');"
                " c.textContent = t; c.style.opacity = '1';"
                " clearTimeout(window.__capT);"
                " window.__capT = setTimeout(() => c.style.opacity = '0', ms); }",
                [text, int(durs[i] * 1000)])
            start = time.monotonic() - t0
            starts.append(start)
            actions[i]()
            # Next segment starts after this narration + gap, or after the
            # action finishes, whichever is later. Voice follows the text.
            next_start = max(start + durs[i] + GAP, time.monotonic() - t0 + 0.15)

        end = starts[-1] + durs[-1] + TAIL
        wait = end - (time.monotonic() - t0)
        if wait > 0:
            pg.wait_for_timeout(int(wait * 1000))
        ctx.close()
        b.close()

    webms = [f for f in os.listdir(WORK) if f.endswith(".webm")]
    webm = os.path.join(WORK, max(webms, key=lambda f: os.path.getmtime(os.path.join(WORK, f))))
    return webm, starts, end


def find_marker_end(webm):
    """Time (s) of the last magenta marker frame in the recording."""
    frames = os.path.join(WORK, "marker_frames")
    os.makedirs(frames, exist_ok=True)
    for f in os.listdir(frames):
        os.remove(os.path.join(frames, f))
    run("ffmpeg", "-y", "-v", "error", "-i", webm,
        "-vf", "fps=30,scale=160:90", "-frames:v", "300",
        os.path.join(frames, "f%04d.png"))
    last = None
    for name in sorted(os.listdir(frames)):
        img = Image.open(os.path.join(frames, name)).convert("RGB")
        px = list(img.getdata())
        magenta = sum(1 for r, g, b in px if r > 180 and g < 90 and b > 180)
        if magenta > len(px) * 0.6:
            last = int(name[1:5])
    if last is None:
        raise RuntimeError("sync marker not found in recording")
    # Frame `last` (1-based at 30 fps) still shows the marker; timeline
    # zero (marker hidden) is the end of that frame.
    return last / 30.0


def mux(webm, clips, starts, total):
    offset = find_marker_end(webm)
    print(f"marker ends at {offset:.3f}s in recording; caption starts",
          [round(s, 2) for s in starts])
    inputs, filters = [], []
    for i, (clip, s) in enumerate(zip(clips, starts)):
        inputs += ["-i", clip]
        filters.append(f"[{i + 1}:a]adelay={int(s * 1000)}:all=1[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(len(clips)))
    filters.append(f"{mix}amix=inputs={len(clips)}:normalize=0,"
                   f"apad,atrim=0:{total:.3f},alimiter=limit=0.89[aout]")
    run("ffmpeg", "-y", "-v", "error",
        "-ss", f"{offset:.3f}", "-i", webm, *inputs,
        "-filter_complex", ";".join(filters),
        "-map", "0:v", "-map", "[aout]",
        "-vf", "scale=1280:720,fps=30,format=yuv420p",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-r", "30", "-vsync", "cfr",
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        "-t", f"{total:.3f}", "-movflags", "+faststart",
        "docs/exitcheck-demo.mp4")
    with open(os.path.join(WORK, "timeline.json"), "w") as f:
        json.dump({"starts": starts, "marker_offset": offset, "total": total}, f)


if __name__ == "__main__":
    clips, durs = make_tts()
    webm, starts, total = record(durs)
    mux(webm, clips, starts, total)
    print(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_type,width,height,r_frame_rate",
         "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1",
         "docs/exitcheck-demo.mp4"]).decode())
