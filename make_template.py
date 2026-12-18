import re
import sys
from pathlib import Path
 
ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "game" / "build" / "web-cache"
OUT = ROOT / "web_template.tmpl"
 
# ---- edit these to restyle -------------------------------------------------
PAGE_BG = "#0c1c1e"          # color of the bars around the game
TITLE = "TRAIL GUIDE"
SUBTITLE = "A Facilitation Adventure"
LOADING_TEXT = "Packing the backpacks..."
# ---------------------------------------------------------------------------
 
CSS = """
    /* ===== Trail Guide theme (added by make_template.py) ===== */
    html, body {
        margin: 0 !important;
        padding: 0 !important;
        width: 100% !important;
        height: 100% !important;
        overflow: hidden !important;          /* no scrollbars, no page scrolling */
        background: __PAGE_BG__ !important;   /* seamless bars around the game */
        font-family: Arial, Helvetica, sans-serif;
    }
    #transfer { display: none !important; }   /* old grey progress bar, replaced below */
 
    #loadscreen {
        position: fixed; inset: 0; z-index: 20;
        overflow: hidden; pointer-events: none;
        background:
            radial-gradient(1.5px 1.5px at 8% 6%, #fff 60%, transparent 61%),
            radial-gradient(1px 1px at 17% 14%, #fff 60%, transparent 61%),
            radial-gradient(2px 2px at 26% 5%, #fff 60%, transparent 61%),
            radial-gradient(1px 1px at 34% 18%, #fff 60%, transparent 61%),
            radial-gradient(1.5px 1.5px at 45% 8%, #fff 60%, transparent 61%),
            radial-gradient(1px 1px at 53% 15%, #fff 60%, transparent 61%),
            radial-gradient(2px 2px at 61% 4%, #fff 60%, transparent 61%),
            radial-gradient(1px 1px at 70% 12%, #fff 60%, transparent 61%),
            radial-gradient(1.5px 1.5px at 88% 7%, #fff 60%, transparent 61%),
            radial-gradient(1px 1px at 94% 17%, #fff 60%, transparent 61%),
            radial-gradient(1px 1px at 4% 20%, #fff 60%, transparent 61%),
            linear-gradient(180deg, #1c1846 0%, #6a3a6e 16%, #e26464 28%,
                            #1e4040 28.2%, #12303a 60%, #0c2026 100%);
        transition: opacity .6s ease;
    }
    #loadscreen.done { opacity: 0; }
 
    .ls-moon {
        position: absolute; right: 18%; top: 7%;
        width: clamp(40px, 6vw, 76px); aspect-ratio: 1; border-radius: 50%;
        background: #f0f0e1;
        box-shadow: 0 0 0 10px rgba(240,240,225,.10), 0 0 0 26px rgba(240,240,225,.07),
                    0 0 80px 30px rgba(240,240,225,.18);
    }
    .ls-trees-far, .ls-trees-near {
        position: absolute; left: 0; right: 0; background-repeat: repeat-x;
    }
    .ls-trees-far {
        bottom: 56%; height: 14vh; opacity: .8;
        background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='46' height='100' viewBox='0 0 46 100' preserveAspectRatio='none'><polygon points='23,0 46,100 0,100' fill='%232c4258'/></svg>");
        background-size: 46px 100%;
    }
    .ls-trees-near {
        bottom: 0; height: 36vh;
        background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='120' height='100' viewBox='0 0 120 100' preserveAspectRatio='none'><polygon points='30,0 60,100 0,100' fill='%230e1c2c'/><polygon points='90,18 120,100 60,100' fill='%23101f30'/></svg>");
        background-size: 120px 100%;
        -webkit-mask-image: linear-gradient(180deg, #000 55%, transparent);
                mask-image: linear-gradient(180deg, #000 55%, transparent);
        opacity: .9;
    }
    .ls-glow {
        position: absolute; left: 50%; bottom: -14vh; width: 70vmin; aspect-ratio: 1;
        transform: translateX(-50%); border-radius: 50%;
        background: radial-gradient(circle, rgba(255,150,60,.28), transparent 65%);
    }
    .ff {
        position: absolute; width: 5px; height: 5px; border-radius: 50%;
        background: #fff6b0; box-shadow: 0 0 10px 4px rgba(255,240,130,.55);
        animation: ff-float 7s ease-in-out infinite, ff-blink 2.4s ease-in-out infinite;
    }
    @keyframes ff-float {
        0%, 100% { transform: translate(0, 0); }
        50%      { transform: translate(26px, -22px); }
    }
    @keyframes ff-blink { 0%, 100% { opacity: .25; } 50% { opacity: 1; } }
 
    .ls-center {
        position: absolute; left: 0; right: 0; top: 24%;
        display: flex; flex-direction: column; align-items: center; text-align: center;
        padding: 0 16px;
    }
    .ls-title {
        font-weight: 900; letter-spacing: .02em; line-height: 1;
        font-size: clamp(44px, 10vw, 128px); color: #ffe296;
        text-shadow: 0.04em 0.04em 0 #28140a;
        animation: ls-bob 3.4s ease-in-out infinite;
    }
    @keyframes ls-bob { 0%, 100% { transform: translateY(-4px); } 50% { transform: translateY(5px); } }
    .ls-sub {
        margin-top: .5em; font-weight: 700; color: #f0f6f2;
        font-size: clamp(16px, 3.2vw, 40px); text-shadow: 2px 2px 0 rgba(0,0,0,.8);
    }
    .ls-bar {
        position: relative; margin-top: clamp(28px, 6vh, 64px);
        width: min(420px, 70vw); height: 18px; border-radius: 9px; overflow: hidden;
        background: #1e2c2e; border: 2px solid #e6f0eb; box-sizing: border-box;
    }
    .ls-bar i {
        position: absolute; top: 0; bottom: 0; width: 38%; border-radius: 9px;
        background: linear-gradient(90deg, #c89228, #ffe296);
        animation: ls-slide 1.5s ease-in-out infinite;
    }
    @keyframes ls-slide { 0% { left: -40%; } 100% { left: 102%; } }
 
    /* the status message pygbag updates ("Loading...", "installing ...") */
    #infobox {
        position: fixed !important; left: 50% !important; top: auto !important;
        bottom: 12% !important; transform: translateX(-50%);
        background: rgba(12,28,30,.88) !important; color: #f0f6f2 !important;
        border: 2px solid #ffe296; border-radius: 999px;
        padding: 10px 28px !important; white-space: nowrap;
        font: 700 clamp(14px, 2vw, 19px) Arial, Helvetica, sans-serif !important;
        letter-spacing: .03em;
    }
"""
 
HTML = """<div id="loadscreen">
        <div class="ls-moon"></div>
        <div class="ls-trees-far"></div>
        <div class="ls-trees-near"></div>
        <div class="ls-glow"></div>
        <span class="ff" style="left:12%;top:58%"></span>
        <span class="ff" style="left:24%;top:72%;animation-delay:-2s"></span>
        <span class="ff" style="left:38%;top:64%;animation-delay:-4s"></span>
        <span class="ff" style="left:63%;top:68%;animation-delay:-1s"></span>
        <span class="ff" style="left:77%;top:60%;animation-delay:-3s"></span>
        <span class="ff" style="left:88%;top:74%;animation-delay:-5s"></span>
        <div class="ls-center">
            <div class="ls-title">__TITLE__</div>
            <div class="ls-sub">__SUBTITLE__</div>
            <div class="ls-bar"><i></i></div>
        </div>
    </div>
    <script>
        // fade the loading screen out as soon as pygbag hides its message box (= game started)
        (function () {
            var timer = setInterval(function () {
                // looked up on every tick: this script runs before #infobox exists
                var screen = document.getElementById("loadscreen");
                var box = document.getElementById("infobox");
                if (screen && box && box.style.display === "none") {
                    clearInterval(timer);
                    screen.classList.add("done");
                    setTimeout(function () { screen.style.display = "none"; }, 700);
                }
            }, 150);
        })();
    </script>
"""
 
 
def replace_once(text, old, new, what):
    if text.count(old) != 1:
        sys.exit(f"Could not find the {what} in the cached template "
                 f"(found {text.count(old)} times). Send me the template and I'll adjust the script.")
    return text.replace(old, new)
 
 
def main():
    cached = sorted(CACHE.glob("*.tmpl"))
    if not cached:
        sys.exit(f"No cached template in {CACHE}.\n"
                 "Run  pygbag --build game  once first, then run this script again.")
    src = cached[0].read_text(encoding="utf-8")
 
    # 1. page color pygbag paints once the game starts (the grey side bars)
    src = replace_once(src, 'platform.document.body.style.background = "#7f7f7f"',
                       f'platform.document.body.style.background = "{PAGE_BG}"', "grey page color")
 
    # 2. no "Ready to start! Please click/touch page" wait
    pattern = re.compile(
        r"    if not platform\.window\.MM\.UME:\n(?:.*\n)*?"
        r"        while not platform\.window\.MM\.UME:\n"
        r"            await asyncio\.sleep\(\.1\)\n")
    src, n = pattern.subn("    __import__(__name__).__file__ = main  # no click-to-start wait\n", src)
    if n != 1:
        sys.exit("Could not find the 'Ready to start' block in the cached template.")
 
    # 3. theme CSS (added last so it overrides the defaults)
    css = CSS.replace("__PAGE_BG__", PAGE_BG)
    src = replace_once(src, "    </style>", css + "    </style>", "</style> tag")
 
    # 4. loading screen markup, right after <body>
    html = HTML.replace("__TITLE__", TITLE).replace("__SUBTITLE__", SUBTITLE)
    src = replace_once(src, "<body>", "<body>\n\n    " + html, "<body> tag")
 
    # 5. friendlier loading message
    src = replace_once(src, '<div id="infobox">Loading, please wait ...</div>',
                       f'<div id="infobox">{LOADING_TEXT}</div>', "loading message")
 
    OUT.write_text(src, encoding="utf-8")
    print(f"Wrote {OUT.name} (from {cached[0].name})")
 
 
if __name__ == "__main__":
    main()