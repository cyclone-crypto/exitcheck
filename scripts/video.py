import subprocess, os, json
from gtts import gTTS
from playwright.sync_api import sync_playwright

SEGMENTS = [
    ("This is ExitCheck. Before you buy a Solana token, it answers one question: can you sell it back?", "home"),
    ("No wallet to connect. Just paste a token address, or tap a real example. Let's check BONK.", "bonk"),
    ("Green light, one hundred out of one hundred. Over a million dollars sits in its pools, and the oldest pool is years old.", "bonk_result"),
    ("Here is the part that matters. Selling one thousand dollars worth returns about nine hundred ninety dollars. The exit door is wide open.", "sell"),
    ("Now the opposite: a brand-new launchpad token, the kind shared in group chats every day.", "new"),
    ("Red light. Only a few hundred dollars of liquidity, and the pool is about an hour old.", "new_result"),
    ("Try to sell one hundred dollars worth, and you get back roughly sixty-eight. Sell a thousand, and most of it is gone. That is the trap ExitCheck shows you before you buy.", "new_sell"),
    ("Every verdict explains itself in plain words, including mint and freeze authority, checked live on Solana.", "reasons"),
    ("And you can copy a share text, or download a share card, to warn a friend in one tap.", "share"),
    ("ExitCheck. Powered by CoinGecko onchain data. Check the exit, before you buy.", "end"),
]

def tts():
    os.makedirs("/tmp/exitvid", exist_ok=True)
    durs = []
    for i, (text, _) in enumerate(SEGMENTS):
        path = f"/tmp/exitvid/seg{i}.mp3"
        gTTS(text, lang="en", tld="com").save(path)
        out = subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",path]).decode().strip()
        durs.append(float(out))
    return durs

durs = tts()
print("durations", [round(d,1) for d in durs], "total", round(sum(durs),1))

CURSOR_JS = """
() => {
  const c=document.createElement('div');c.id='cursor';
  c.style.cssText='position:fixed;width:22px;height:22px;border-radius:50%;background:rgba(46,229,157,.9);border:3px solid #fff;z-index:99999;pointer-events:none;transition:all .7s ease;left:640px;top:360px;box-shadow:0 2px 12px rgba(0,0,0,.5)';
  document.body.appendChild(c);
  const cap=document.createElement('div');cap.id='caption';
  cap.style.cssText='position:fixed;left:50%;transform:translateX(-50%);bottom:26px;max-width:1060px;background:rgba(5,8,20,.88);color:#fff;font:600 25px system-ui;padding:14px 22px;border-radius:14px;z-index:99998;text-align:center;line-height:1.35';
  document.body.appendChild(cap);
}
"""

def move(pg, x, y):
    pg.evaluate(f"document.getElementById('cursor').style.left='{x}px';document.getElementById('cursor').style.top='{y}px'")
    pg.mouse.move(x, y)

def caption(pg, text):
    pg.evaluate("(t)=>{document.getElementById('caption').textContent=t}", text)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width":1280,"height":720},
                        record_video_dir="/tmp/exitvid", record_video_size={"width":1280,"height":720})
    pg = ctx.new_page()
    pg.goto("http://localhost:8091/")
    pg.wait_for_timeout(900)
    pg.evaluate(CURSOR_JS)

    def seg(i, fn=None):
        caption(pg, SEGMENTS[i][0])
        if fn: fn()
        pg.wait_for_timeout(int(durs[i]*1000))

    seg(0, lambda: move(pg, 640, 300))
    def click_bonk():
        box = pg.locator(".chip").nth(0).bounding_box()
        move(pg, box["x"]+box["width"]/2, box["y"]+box["height"]/2)
        pg.wait_for_timeout(750)
        pg.locator(".chip").nth(0).click()
        pg.wait_for_selector("#result", state="visible", timeout=30000)
    seg(1, click_bonk)
    seg(2, lambda: move(pg, 500, 300))
    def to_sell():
        pg.evaluate("document.querySelector('#sell').scrollIntoView({behavior:'smooth',block:'center'})")
        pg.wait_for_timeout(900); move(pg, 900, 420)
    seg(3, to_sell)
    def click_new():
        pg.evaluate("window.scrollTo({top:0,behavior:'smooth'})"); pg.wait_for_timeout(900)
        box = pg.locator(".chip").nth(2).bounding_box()
        move(pg, box["x"]+box["width"]/2, box["y"]+box["height"]/2)
        pg.wait_for_timeout(750)
        pg.locator(".chip").nth(2).click()
        pg.wait_for_timeout(3500)
    seg(4, click_new)
    seg(5, lambda: move(pg, 500, 300))
    seg(6, to_sell)
    def to_reasons():
        pg.evaluate("document.querySelector('#reasons').scrollIntoView({behavior:'smooth',block:'center'})")
        pg.wait_for_timeout(900); move(pg, 640, 380)
    seg(7, to_reasons)
    def to_share():
        pg.evaluate("document.querySelector('#share').scrollIntoView({behavior:'smooth',block:'center'})")
        pg.wait_for_timeout(900)
        box = pg.locator("#share").bounding_box()
        move(pg, box["x"]+box["width"]/2, box["y"]+box["height"]/2)
        pg.wait_for_timeout(750); pg.click("#share")
    seg(8, to_share)
    def to_top():
        pg.evaluate("window.scrollTo({top:0,behavior:'smooth'})"); pg.wait_for_timeout(900); move(pg, 640, 280)
    seg(9, to_top)
    ctx.close(); b.close()

# mux
webms = [f for f in os.listdir("/tmp/exitvid") if f.endswith(".webm")]
webm = "/tmp/exitvid/" + max(webms, key=lambda f: os.path.getmtime("/tmp/exitvid/"+f))
with open("/tmp/exitvid/list.txt","w") as f:
    for i in range(len(SEGMENTS)): f.write(f"file '/tmp/exitvid/seg{i}.mp3'\n")
subprocess.check_call(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i","/tmp/exitvid/list.txt","-c:a","aac","/tmp/exitvid/voice.m4a"])
# video starts ~0.9s before first caption; trim that lead-in
subprocess.check_call(["ffmpeg","-y","-v","error","-ss","0.9","-i",webm,"-i","/tmp/exitvid/voice.m4a",
    "-vf","scale=1280:720","-c:v","libx264","-pix_fmt","yuv420p","-r","30","-c:a","aac","-shortest",
    "docs/exitcheck-demo.mp4"])
print(subprocess.check_output(["ffprobe","-v","error","-show_entries","stream=codec_type,width,height","-show_entries","format=duration","-of","default=noprint_wrappers=1","docs/exitcheck-demo.mp4"]).decode())
