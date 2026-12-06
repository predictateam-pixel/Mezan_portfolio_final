# app.py  |  run: pip install streamlit requests  ->  streamlit run app.py
# Requires Streamlit >= 1.40 (st.pills, st.dialog, container keys)
# Put your local files next to this file, e.g.  assets/mezan.jpeg , assets/reel1.mp4 , assets/reel1_cover.jpg
import base64, datetime, html as _h, io, mimetypes, os, re
import requests
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image, ImageOps

st.set_page_config(page_title="Md. Mezan Mallik | Creative Portfolio", page_icon="🎬",
                   layout="wide", initial_sidebar_state="collapsed")

# ============ CONFIG: edit only this block ============
CONFIG = {
    "instagramUrl": "https://www.instagram.com/_mezan._.sky_?obrf=NDdnbmg3andqZGRx",
    "showPhone": False,      # True only if it is a business number
    "formEndpoint": "",      # Formspree / Getform URL
    "photo": "assets/mezan.jpeg",   # local path or URL (works even if the file sits in the repo root)
    "aboutExtra": ["I am a Graphic Designer and Video Editor passionate about creating visually engaging digital experiences.",
        "My work combines creativity, storytelling, and modern design tools to deliver impactful visual content."],
    "skills": {
        "Video Editing": ["Adobe Premiere Pro", "CapCut", "After Effects"],
        "Graphic Design": ["Photoshop", "Illustrator", "Canva"],
        "AI & Creative Tools": ["Midjourney", "ChatGPT", "Leonardo AI"],
        "Visual Storytelling": ["Branding", "Social Media Design", "Content Strategy"],
        "Digital Content": ["Instagram Reels", "YouTube Shorts", "Advertisement Design"],
    },
    "experience": [{
        "title": "Freelance Graphic Designer",
        "org": "Self Employed",
        "date": "2024 - Present",
        "desc": "Creating social media creatives, thumbnails, advertisements and branding materials."
    }],        # {"title","org","date","desc"}
    "education": [{
        "title": "Secondary Education",
        "org": "St Peter's High School",
        "date": "2026",
        "desc": "class IX student"
    }],
}

# item fields: title, desc, cover, video (local .mp4 / YouTube / Vimeo / Drive link), gallery:[], link, ratio
# Use forward slashes in paths: "assets/thumbnails/thumbnail_01.jpg"  (backslashes are also converted)
CATS = [
    {"id": "reels", "name": "Reels & short-form video editing", "sub": "Vertical stories built for scrolling.", "layout": "strip", "ratio": "9/16", "items": [
        "assets\\reels\\reel_02.mp4",
        "assets\\reels\\reel_03.mp4",
        "assets\\reels\\reel_04.mp4",
        "assets\\reels\\reel_05.mp4"
    ]},
    {"id": "motion", "name": "Designed to move.", "tab": "Motion Graphics", "sub": "Exploring motion, typography, animation, and visual expression through dynamic creative compositions.", "layout": "bento", "ratio": "16/9", "items": [
        "assets\motion\motion_01.mp4",
        "assets\motion\motion_03.mp4"
    ]},
    {"id": "thumbs", "name": "Thumbnail design", "sub": "Clean composition and readable type.", "layout": "grid", "ratio": "16/9",
     "items": ["assets/thumbnails/thumbnail_01.jpg", "assets/thumbnails/thumbnail_02.jpg", "assets/thumbnails/thumbnail_03.jpg"]},
    {"id": "doc", "name": "Documentary", "sub": "Footage shaped into structured stories.", "layout": "wide", "ratio": "21/9", "items": []},
    {"id": "ugc", "name": "UGC ads", "sub": "Creator-style ads that feel natural.", "layout": "strip", "ratio": "9/16", "items": [
        "assets\\ugc\\ugc_01.mp4",
        "assets\\ugc\\ugc_02.mp4"
    ]},
    {"id": "product", "name": "Product ads", "sub": "Cinematic presentation for products.", "layout": "grid", "ratio": "16/9", "items": [
        "assets\\product_ads\\product_02.mp4",
        "assets\\product_ads\\product_02.mp4"
    ]},
   {"id": "ai", "name": "AI model", "sub": "AI-assisted model imagery and visual concepts.",
 "layout": "grid", "ratio": "4/5",
 "items": [
    {"title": "Jarvis AI Assistant",
     "desc": "Interactive Jarvis-style AI interface",
     "cover": "assets/ai_model/jarvis.jpg",
     "link": "https://mezansky.netlify.app"},
 ]},
    {"id": "creative Designing Portfolio", "name": "creative Designing Portfolio",
     "sub": "Passionate Graphic Designer crafting eye-catching designs, brand identities, and digital experiences that leave a lasting impression.",
     "layout": "grid", "ratio": "4/5",
     "items": [
        {"title": "Creative Designer Portfolio",
         "desc": "Brand identities and digital experiences",
         "cover": "assets/design_portfolio/image.png",
         "link": "https://creative-designer-portfolio-delta.vercel.app/"},
     ]},
    {"id": "invite", "name": "Invitation cards", "sub": "Elegant layouts, typography and detail.", "layout": "mason", "ratio": "4/5",
     "items": ["assets/invitations/invitation_01.jpg", "assets/invitations/invitation_02.jpg", "assets/invitations/invitation_03.jpg"]},
]
# ======================================================

IG = CONFIG["instagramUrl"]
esc = lambda s: _h.escape(str(s or ""), quote=True)
md = lambda s: st.markdown(s, unsafe_allow_html=True)
slug = lambda s: re.sub(r"[^a-zA-Z0-9_-]+", "-", str(s)).strip("-").lower()
SL = ["MEZAN", "VISUALS", "STORIES", "IMPACT"]
NAV = [("home", "Home"), ("about", "About"), ("services", "Services"), ("work", "Work"), ("skills", "Skills"), ("contact", "Contact")]

# ---------- local file helpers ----------
BASE = os.path.dirname(os.path.abspath(__file__))

MISSING = set()

@st.cache_data(show_spinner=False, ttl=60)
def _file_index():
    idx = {}
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if not d.startswith((".", "__")) and d not in ("node_modules", "venv")]
        for f in files:
            idx.setdefault(f.lower(), os.path.join(root, f))
    return idx

def local(u):
    """Return the real file path if u is a local file (relative to app.py or the current folder), else u unchanged."""
    u = str(u or "").replace("\\", "/")          # Windows paths (assets\\a.jpg) -> assets/a.jpg
    if not u or u.startswith(("http://", "https://", "data:", "//")): return u
    for b in (BASE, os.getcwd()):
        fp = os.path.join(b, u)
        if os.path.isfile(fp): return fp
    # fallback for deployed (Linux) servers: ignore letter case and folder, match by file name
    hit = _file_index().get(os.path.basename(u).lower())
    if hit: return hit
    MISSING.add(u)
    return u

@st.cache_data(show_spinner=False)
def _data_uri(fp, mtime, maxw):
    """Resize a local image and embed it, so plain HTML <img> can show it."""
    try:
        im = ImageOps.exif_transpose(Image.open(fp))
        im.thumbnail((maxw, maxw * 2))
        buf = io.BytesIO()
        if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
            im.convert("RGBA").save(buf, "PNG", optimize=True); mime = "image/png"
        else:
            im.convert("RGB").save(buf, "JPEG", quality=84, optimize=True); mime = "image/jpeg"
        return f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode()
    except Exception:
        with open(fp, "rb") as f:
            return f"data:{mimetypes.guess_type(fp)[0] or 'image/jpeg'};base64," + base64.b64encode(f.read()).decode()

def src(u, maxw=900):
    fp = local(u)
    return _data_uri(fp, os.path.getmtime(fp), maxw) if os.path.isfile(fp) else str(u or "")

# ---------- items: plain file paths are allowed ----------
VID_EXT = (".mp4", ".mov", ".webm", ".mkv", ".m4v", ".avi")
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp")

def _norm(it):
    """"assets/a.jpg" -> image item, "assets/a.mp4" -> video item (title taken from the file name)."""
    if isinstance(it, str):
        if not it.lower().startswith("http"): it = it.replace("\\", "/")
        low = it.lower().split("?")[0]
        if low.startswith("http") and any(k in low for k in ("youtu", "vimeo.com", "drive.google.com")):
            return {"title": "Video", "video": it}                       # online video link
        if low.startswith("http") and not low.endswith(IMG_EXT + VID_EXT):
            host = it.split("//", 1)[-1].split("/")[0].replace("www.", "")
            return {"title": host, "link": it}                           # website link
        title = os.path.splitext(os.path.basename(low))[0].replace("_", " ").replace("-", " ").title()
        return {"title": title, "video": it} if low.endswith(VID_EXT) else {"title": title, "cover": it}
    return it
for _c in CATS:
    _c["items"] = [_norm(i) for i in _c["items"]]

@st.cache_data(show_spinner=False)
def _vthumb(fp, mtime):
    """Cover frame of a local video (needs: pip install opencv-python-headless). Returns "" if unavailable."""
    try:
        import cv2
        cap = cv2.VideoCapture(fp); cap.set(cv2.CAP_PROP_POS_MSEC, 1000)
        ok, fr = cap.read()
        if not ok:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0); ok, fr = cap.read()
        cap.release()
        if not ok: return ""
        im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)); im.thumbnail((900, 1600))
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=82)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    except Exception:
        return ""

def vthumb(u):
    fp = local(u)
    return _vthumb(fp, os.path.getmtime(fp)) if os.path.isfile(fp) else ""

CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');
:root{--abyss:#060D21;--mid:#102552;--navy:#0A1838;--surf:#132A5A;--raise:#1A3770;--blue:#4D9BFF;--sky:#7CC4FF;--cyan:#5EEAD4;--champ:#E9D3A0;--t1:#F5F8FF;--t2:#9FB3D9;--t3:#6B82AD;--line:rgba(124,196,255,.14);--lineh:rgba(124,196,255,.35);
--hd:'Anton','Impact','Arial Narrow',sans-serif;--bd:'Inter',system-ui,sans-serif;--mono:'JetBrains Mono',ui-monospace,monospace}
#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"],[data-testid="stStatusWidget"]{display:none!important;visibility:hidden}
header[data-testid="stHeader"]{background:transparent;pointer-events:none;z-index:95}
[data-testid="stSidebarCollapsedControl"],[data-testid="stExpandSidebarButton"]{pointer-events:auto;color:var(--t1)}
[data-testid="stSidebarCollapsedControl"] *,[data-testid="stExpandSidebarButton"] *{color:var(--t1)!important}
html,[data-testid="stMain"]{scroll-behavior:smooth}
.stApp{background:var(--abyss);color:var(--t1);font:400 16px/1.65 var(--bd)}
[data-testid="stMainBlockContainer"],.block-container{padding:0!important;max-width:100%!important}
[data-testid="stMainBlockContainer"]>[data-testid="stVerticalBlock"]{gap:0}
.stApp a{color:inherit;text-decoration:none}
.stMarkdown p,.stMarkdown li{color:var(--t2);font-family:var(--bd);font-size:16px}
iframe[height="0"]{display:none}
:focus-visible{outline:2px solid var(--sky)!important;outline-offset:3px}
#prog{position:fixed;top:0;left:0;height:2px;width:0;background:var(--blue);box-shadow:0 0 12px var(--blue);z-index:1000000}
/* sections */
[class*="st-key-sec-"]{padding:clamp(70px,10vw,130px) max(clamp(18px,4vw,40px),calc((100% - 1200px)/2));position:relative}
.st-key-sec-about,.st-key-sec-work,.st-key-sec-contact{background:var(--navy)}
.st-key-sec-foot{padding-top:46px;padding-bottom:28px;border-top:1px solid var(--line)}
.tc{font:500 12px var(--mono);letter-spacing:.1em;color:var(--champ)}
.h2{font:400 clamp(44px,8vw,110px)/.9 var(--hd);text-transform:uppercase;margin:10px 0 18px;letter-spacing:.01em;color:var(--t1)}
.stMarkdown .lead{color:var(--t2);max-width:60ch}
/* nav */
nav.top{position:fixed;top:2px;left:0;right:0;z-index:90;display:grid;grid-template-columns:1fr auto 1fr;align-items:center;padding:14px clamp(18px,4vw,40px);background:linear-gradient(rgba(6,13,33,.85),transparent)}
nav.top .links{display:flex;gap:30px;grid-column:2}
nav.top .links a{font-size:14px;color:var(--t2);transition:color .2s;padding:4px 0;border-bottom:2px solid transparent}
nav.top .links a:hover{color:var(--t1);border-color:var(--blue)}
.pill{grid-column:3;justify-self:end;padding:10px 22px;border-radius:999px;border:1px solid var(--lineh);font-size:14px;transition:.25s;color:var(--t1)!important}
.pill:hover{background:var(--blue);border-color:var(--blue);color:#04122e!important}
[data-testid="stSidebar"]{background:var(--mid)}
[data-testid="stSidebar"] .menu a{display:block;font:400 clamp(40px,6vw,64px)/1.1 var(--hd);text-transform:uppercase;color:var(--t2);transition:.2s}
[data-testid="stSidebar"] .menu a:hover{color:var(--sky);padding-left:14px}
/* hero */
.st-key-hero{position:relative;height:100vh;min-height:640px;overflow:hidden;background:radial-gradient(900px 650px at 78% 12%,var(--raise),transparent 65%),linear-gradient(180deg,var(--mid),var(--abyss) 92%)}
.st-key-hero [data-testid="stElementContainer"]:not([class*="st-key-nxt"]),.st-key-hero [data-testid="stMarkdown"],.st-key-hero [data-testid="stMarkdownContainer"]{position:static!important;width:auto}
.st-key-hero:after{content:"";position:absolute;inset:0;opacity:.035;pointer-events:none;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence baseFrequency='.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='160' height='160' filter='url(%23n)'/%3E%3C/svg%3E")}
.word{position:absolute;left:0;right:0;top:50%;transform:translateY(-50%);text-align:center;font:400 clamp(120px,27vw,400px)/.85 var(--hd);text-transform:uppercase;background:linear-gradient(180deg,#fff 10%,var(--sky) 100%);-webkit-background-clip:text;background-clip:text;color:transparent;z-index:1;animation:wd .45s}
@keyframes wd{from{opacity:0;transform:translateY(-44%)}to{opacity:1;transform:translateY(-50%)}}
.orb{position:absolute;right:6%;top:9%;width:min(52vw,600px);z-index:2;pointer-events:none;mix-blend-mode:screen;transition:transform 1s cubic-bezier(.2,.8,.2,1);filter:drop-shadow(0 0 60px rgba(77,155,255,.45))}
.orb svg{width:100%}.orb img{width:100%;max-height:80vh;object-fit:contain}
.cap{position:absolute;z-index:3;font:500 11px/1.8 var(--mono);letter-spacing:.16em;color:var(--t2);text-transform:uppercase}
.c1{left:clamp(18px,5vw,64px);top:150px;border-left:2px solid var(--blue);padding-left:14px;color:var(--t1)}
.c2{right:clamp(18px,4vw,50px);top:58%;max-width:150px}
.c3{left:clamp(18px,5vw,64px);bottom:44px;max-width:280px;text-transform:none;letter-spacing:.02em;font:400 14px/1.6 var(--bd)}
.c3 p{color:var(--t2);font-size:14px}.c3 .btns{display:flex;gap:10px;margin-top:14px;flex-wrap:wrap}
.btn{display:inline-flex;padding:12px 22px;border-radius:999px;font:500 13px var(--bd);border:1px solid var(--lineh);cursor:pointer;background:transparent;color:var(--t1)!important;transition:.25s}
.btn:hover{border-color:var(--sky);transform:translateY(-2px)}
.btn.p{background:var(--blue);border-color:var(--blue);color:#04122e!important}.btn.p:hover{background:var(--sky)}
.st-key-nxt{position:absolute;z-index:3;right:clamp(18px,4vw,50px);top:46%;width:auto}
.st-key-nxt button{width:62px;height:62px;border-radius:50%;border:1px solid var(--t1);background:rgba(16,37,82,.4);color:var(--t1);font-size:22px;padding:0}
.st-key-nxt button:hover{background:var(--blue);border-color:var(--blue);color:#04122e}
.cnt{position:absolute;z-index:3;right:clamp(18px,4vw,50px);bottom:44px;display:flex;gap:14px;align-items:center;font:500 12px var(--mono);color:var(--t1)}
.cnt i{display:block;width:150px;height:2px;background:var(--line)}.cnt b{display:block;height:2px;background:var(--sky);transition:width .6s}
.rec{display:inline-flex;align-items:center;gap:8px}.rec b{width:9px;height:9px;border-radius:50%;background:var(--cyan);box-shadow:0 0 10px var(--cyan);animation:rec 1.6s infinite}@keyframes rec{50%{opacity:.25}}
/* glass + info */
[class*="st-key-glass"]{background:rgba(19,42,90,.55);border:1px solid var(--line);border-radius:20px;padding:26px;backdrop-filter:blur(10px)}
[class*="st-key-glass-svc"]{transition:.25s;height:100%}[class*="st-key-glass-svc"]:hover{transform:translateY(-4px);border-color:var(--lineh);background:var(--surf)}
.svc-h{font:400 24px/1.1 var(--hd);text-transform:uppercase;margin:12px 0 8px;letter-spacing:.02em;color:var(--t1)}
.info div{display:flex;justify-content:space-between;gap:14px;padding:13px 0;border-bottom:1px solid var(--line);font-size:14px;color:var(--t1)}.info div:last-child{border:0}.info span{color:var(--t3)}
.chips{display:flex;flex-wrap:wrap;gap:8px}.chip{font-size:13px;padding:6px 12px;border-radius:99px;background:var(--mid);border:1px solid var(--line);color:var(--t1)}
.sk-h{font:400 20px var(--hd);text-transform:uppercase;margin-bottom:12px;color:var(--t1)}.note{font-size:13px!important;color:var(--t3)!important}
/* work */
.st-key-filters{position:sticky;top:64px;z-index:20;padding:10px 0;background:linear-gradient(var(--navy) 70%,transparent)}
[data-testid="stBaseButton-pills"],[data-testid="stBaseButton-pillsActive"]{font:500 12px var(--mono);padding:9px 16px;border-radius:999px;border:1px solid var(--line);background:transparent;color:var(--t2)}
[data-testid="stBaseButton-pillsActive"]{background:var(--blue);border-color:var(--blue);color:#04122e}
.cat-h{font:400 clamp(30px,5vw,56px)/1 var(--hd);text-transform:uppercase;margin-top:70px;color:var(--t1)}.sub{color:var(--t2);margin:6px 0 22px;max-width:60ch}
.card{position:relative;display:block;width:100%;border-radius:18px;overflow:hidden;border:1px solid var(--line);background:var(--surf);aspect-ratio:var(--r,16/9);transition:.25s}
.card:hover{border-color:var(--lineh);transform:translateY(-3px)}.card img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform .6s}.card:hover img{transform:scale(1.04)}
.ov{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:flex-end;padding:16px;background:linear-gradient(transparent 45%,rgba(6,13,33,.92))}
.card h4{font:400 20px/1.1 var(--hd);text-transform:uppercase;color:var(--t1);margin:0}.card small{color:var(--t2);font-size:12.5px}
.pl{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:52px;height:52px;border-radius:50%;background:rgba(16,37,82,.6);border:1px solid var(--lineh);display:grid;place-items:center;font-size:14px;color:var(--t1)}.card:hover .pl{background:var(--blue);color:#04122e}
.vid:before,.vid:after{content:"";position:absolute;width:16px;height:16px;border:2px solid var(--sky);z-index:2}.vid:before{top:10px;left:10px;border-right:0;border-bottom:0}.vid:after{bottom:10px;right:10px;border-left:0;border-top:0}
.empty{border-style:dashed;display:grid;place-items:center;text-align:center;padding:20px;background:rgba(19,42,90,.25);color:var(--t3);font-size:13px}.empty:hover{transform:none}.empty b{display:block;color:var(--t2);font:400 18px var(--hd);text-transform:uppercase}
.noimg{background:linear-gradient(135deg,var(--surf),var(--mid))}
/* buttons / form / inputs */
[data-testid="stBaseButton-secondary"],[data-testid="stBaseButton-secondaryFormSubmit"],[data-testid="stBaseButton-primary"],[data-testid="stBaseButton-primaryFormSubmit"]{border-radius:999px;font:500 13px var(--bd);border:1px solid var(--lineh);background:transparent;color:var(--t1);transition:.25s}
[data-testid="stBaseButton-secondary"]:hover{border-color:var(--sky);color:var(--t1)}
[data-testid="stBaseButton-primary"],[data-testid="stBaseButton-primaryFormSubmit"]{background:var(--blue);border-color:var(--blue);color:#04122e}
[data-testid="stBaseButton-primary"]:hover,[data-testid="stBaseButton-primaryFormSubmit"]:hover{background:var(--sky);border-color:var(--sky);color:#04122e}
[class*="st-key-open-"] button{font:500 12px var(--mono);margin-top:4px}
.st-key-cform{background:rgba(19,42,90,.55);border:1px solid var(--line);border-radius:20px;padding:26px;backdrop-filter:blur(10px)}
.st-key-cform label p,.st-key-cform label{font:500 12px var(--mono)!important;color:var(--t2)!important}
.st-key-cform input,.st-key-cform textarea,.st-key-cform [data-baseweb="select"]>div{font:400 15px var(--bd);color:var(--t1);background:var(--navy);border:1px solid var(--line);border-radius:12px}
.st-key-cform input:focus,.st-key-cform textarea:focus{border-color:var(--blue)}
.ci{display:grid;gap:10px;margin:22px 0;color:var(--t2);font-size:15px}.ci b{color:var(--t1);font-weight:500}.row{display:flex;gap:12px;flex-wrap:wrap}
/* timeline */
.two-h{font:400 36px var(--hd);text-transform:uppercase;margin-top:50px;color:var(--t1)}
.tl{border-left:1px solid var(--lineh);padding-left:24px;margin-top:18px}.tl .e{position:relative;padding-bottom:24px}.tl .e:before{content:"";position:absolute;left:-29px;top:7px;width:9px;height:9px;border-radius:50%;background:var(--blue)}.tl .d{font:500 12px var(--mono);color:var(--champ)}.tl h4{font:600 16px var(--bd);color:var(--t1);margin:0}
/* footer */
.ft{display:flex;justify-content:space-between;gap:28px;flex-wrap:wrap}.ft p,.ft a{color:var(--t2);font-size:14px;margin:0}.ft a:hover{color:var(--blue)}.fl{display:flex;gap:18px;flex-wrap:wrap}
.cp{margin-top:30px;padding-top:18px;border-top:1px solid var(--line);font-size:12.5px;color:var(--t3)}
[role="dialog"]{background:var(--abyss);color:var(--t1)}
/* hero layout when a photo is used */
.ph .word{left:clamp(18px,5vw,64px);right:auto;text-align:left;top:40%;font-size:clamp(110px,21vw,340px)}
.ph .orb{top:50%;right:clamp(40px,7vw,120px);width:min(34vw,480px);aspect-ratio:1/1;transform:translateY(-50%);mix-blend-mode:normal;border-radius:50%;overflow:hidden;border:1px solid var(--lineh);box-shadow:0 0 80px rgba(77,155,255,.35)}
.ph .orb img{width:100%;height:100%;max-height:none;object-fit:cover;transform:scale(1.05)}
.ph .c1{top:112px}.ph .c2{top:82%}
.ph .c3{max-width:470px}.ph .c3 p{max-width:340px}
@media(max-width:860px){nav.top .links{display:none}nav.top{grid-template-columns:1fr auto}.pill{grid-column:2}
.orb{width:78vw;right:-6%;top:14%}.c1{top:96px}.c3{bottom:84px}.c2{display:none}.cnt{bottom:30px;left:clamp(18px,5vw,64px);right:auto}
.st-key-nxt{top:auto;bottom:24px;right:18px}.st-key-nxt button{width:54px;height:54px}}
@media(max-width:860px){.st-key-hero{height:auto;min-height:880px}
.ph .word{top:55%;font-size:clamp(90px,26vw,200px)}
.ph .orb{top:104px;right:50%;transform:translateX(50%);width:min(64vw,340px)}
.ph .c1{top:auto;bottom:330px;left:clamp(18px,5vw,64px)}.ph .c3{bottom:90px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
"""
md("<style>" + CSS.replace("\n", " ") + "</style>")

# scroll progress bar (tiny JS helper, everything else is native Streamlit)
components.html("""<script>
const d=window.parent.document;let p=d.getElementById('prog');
if(!p){p=d.createElement('div');p.id='prog';d.body.appendChild(p)}
const m=d.querySelector('[data-testid="stMain"]');
if(m&&!m._pg){m._pg=1;m.addEventListener('scroll',()=>{p.style.width=m.scrollTop/Math.max(1,m.scrollHeight-m.clientHeight)*100+'%'},{passive:true})}
</script>""", height=0)

# ---------- nav + sidebar menu ----------
md('<nav class="top"><div class="links">' + "".join(f'<a href="#{i}">{n}</a>' for i, n in NAV)
   + '</div><a class="pill" href="#contact">Let\'s Connect ↗</a></nav>')
with st.sidebar:
    md('<div class="menu">' + "".join(f'<a href="#{i}">{n}</a>' for i, n in NAV) + '</div>')

# ---------- hero ----------
if "si" not in st.session_state:
    st.session_state.si = 0
def _next(): st.session_state.si = (st.session_state.si + 1) % 4
si = st.session_state.si

ORB = (f'<img src="{esc(src(CONFIG["photo"], 1200))}" alt="Md. Mezan Mallik">' if CONFIG["photo"] else
       '<svg viewBox="0 0 400 420"><defs><radialGradient id="g" cx="50%" cy="34%" r="58%"><stop offset="0" stop-color="#F5F8FF"/><stop offset=".3" stop-color="#7CC4FF"/><stop offset=".7" stop-color="#4D9BFF"/><stop offset="1" stop-color="#102552" stop-opacity="0"/></radialGradient></defs>'
       '<path d="M50 190C50 90 130 25 200 25s150 65 150 165c-32-24-62-30-76-30s-44 18-74 18-44-18-74-18-46 6-76 30z" fill="url(#g)" opacity=".92"/>'
       '<g fill="none" stroke="#7CC4FF" stroke-linecap="round"><path d="M110 195C85 260 130 310 85 410" stroke-width="2.4" opacity=".8"/><path d="M160 200C150 270 190 320 150 415" stroke-width="3" opacity=".7"/><path d="M215 200C225 270 185 330 230 415" stroke-width="2" opacity=".8"/><path d="M270 195C300 255 255 320 310 405" stroke-width="2.6" opacity=".7"/><path d="M320 185C345 235 330 290 360 340" stroke-width="1.6" opacity=".6"/></g></svg>')
tx, ty, rot = [0, -3, 2, -1][si], [0, 2, -2, 3][si], si * 7 - 8
orb_style = "" if CONFIG["photo"] else f"transform:translate({tx}%,{ty}%) rotate({rot}deg)"

with st.container(key="hero"):
    md('<a id="home"></a>'
       f'<div class="hi{" ph" if CONFIG["photo"] else ""}">'
       '<div class="cap c1">AI Creative<br>Graphic Designer<br>Video Editor</div>'
       f'<div class="word" role="heading" aria-level="1">{SL[si]}</div>'
       f'<div class="orb" aria-hidden="true" style="{orb_style}">{ORB}</div>'
       '<div class="cap c2">Creativity<br>meets<br>technology.</div>'
       '<div class="cap c3"><p>I transform ideas into engaging visual experiences through creative design, video editing and AI-assisted content creation.</p>'
       '<div class="btns"><a class="btn p" href="#work">EXPLORE MY WORK</a><a class="btn" href="#contact">LET\'S CONNECT</a></div>'
       f'<p style="margin-top:14px;font-size:13px;color:var(--t3)"><span class="rec"><b></b>Available for freelance</span> · Kolkata, India · <a href="{esc(IG)}" target="_blank" rel="noopener" style="color:var(--sky)">Instagram</a></p></div>'
       f'<div class="cnt"><span>0{si+1} / 04</span><i><b style="width:{(si+1)*25}%"></b></i></div></div>')
    st.button("→", key="nxt", on_click=_next, help="Next slide")

# ---------- about ----------
with st.container(key="sec-about"):
    md('<a id="about"></a>')
    left, right = st.columns([1.2, .8], gap="large")
    with left:
        extra = ("".join(f"<p>{esc(t)}</p>" for t in CONFIG["aboutExtra"]) if CONFIG["aboutExtra"] else
                 '<div class="chips"><span class="chip">Visual storytelling</span><span class="chip">AI-powered workflows</span><span class="chip">Creative design</span></div>')
        md('<span class="tc">00:01</span><div class="h2">Behind the creative work</div>'
           '<p>I\'m Md. Mezan Mallik, a creative based in Kolkata who edits video, designs graphics and builds visuals with AI tools.</p>'
           '<p>I combine creativity, visual storytelling and AI-powered workflows to transform ideas into engaging digital experiences.</p>' + extra)
    with right:
        with st.container(key="glass-info"):
            md('<div class="info"><div><span>Name</span>Md. Mezan Mallik</div><div><span>Location</span>Kolkata, West Bengal, India</div>'
               '<div><span>Identity</span>AI Creative · Graphic Designer · Video Editor</div>'
               '<div><span>Availability</span><i class="rec"><b></b>Open to freelance</i></div></div>')

# ---------- services ----------
SV = [("Reels & short-form video editing", "Engaging vertical videos designed with creative pacing, visual rhythm, smooth transitions and platform-friendly storytelling."),
      ("Thumbnail design", "Visually compelling YouTube thumbnails that combine strong composition, readable typography and attention-grabbing visual concepts."),
      ("Documentary video editing", "Story-focused editing that transforms raw footage into structured, engaging visual narratives."),
      ("UGC ad creation", "Creator-style advertising content designed to communicate product value through natural, engaging visual storytelling."),
      ("Product ad creation", "Premium product-focused advertising creatives combining cinematic visuals, strong presentation and effective storytelling."),
      ("AI model visuals", "AI-assisted model imagery and creative visual concepts for modern digital content."),
      ("creative Designing Portfolio", "Passionate Graphic Designer crafting eye-catching designs, brand identities, and digital experiences that leave a lasting impression."),
      ("Invitation card design", "Elegant invitation designs for special occasions, with thoughtful layouts, typography and details.")]
with st.container(key="sec-services"):
    md('<a id="services"></a><span class="tc">00:02</span><div class="h2">What I create</div>')
    for r in range(0, len(SV), 3):
        cols = st.columns(3, gap="medium")
        for j, (t, d) in enumerate(SV[r:r + 3]):
            with cols[j], st.container(key=f"glass-svc{r+j}"):
                md(f'<span class="tc">0{r+j+1}</span><div class="svc-h">{t}</div><p style="font-size:14px">{d}</p>')

# ---------- work ----------
def _embed(u):
    m = re.search(r"(?:youtu\.be/|v=|embed/)([\w-]{11})", u)
    if m: return "yt", u
    m = re.search(r"drive\.google\.com/file/d/([\w-]+)", u)
    if m: return "if", f"https://drive.google.com/file/d/{m.group(1)}/preview"
    m = re.search(r"vimeo\.com/(\d+)", u)
    return ("if", f"https://player.vimeo.com/video/{m.group(1)}") if m else ("vid", u)

def open_item(it):
    @st.dialog(it.get("title", "Project"), width="large")
    def _d():
        if it.get("video"):
            kind, url = _embed(str(it["video"]))
            if kind == "if":
                components.iframe(url, height=480)
            else:
                url = local(url)                       # local .mp4 -> real file path
                if kind == "vid" and not url.startswith("http") and not os.path.isfile(url):
                    st.warning(f"Video file not found: {it['video']}")
                else:
                    try: st.video(url, autoplay=(kind == "vid"))
                    except TypeError: st.video(url)    # older Streamlit without autoplay
        else:
            for s in [it.get("cover"), *(it.get("gallery") or [])]:
                if s: st.image(local(s))
        if it.get("desc"): st.write(it["desc"])
        if it.get("link"): st.link_button("VIEW PROJECT", it["link"], type="primary")
    _d()

def card_html(it, c):
    v = bool(it.get("video"))
    u = src(it["cover"]) if it.get("cover") else (vthumb(it["video"]) if v else "")
    img = f'<img src="{esc(u)}" alt="{esc(it.get("title"))}" loading="lazy">' if u else ""
    return (f'<div class="card {"vid" if v else ""}{"" if u else " noimg"}" style="--r:{it.get("ratio") or c["ratio"]}">{img}'
            f'{"<span class=pl>▶</span>" if v else ""}<span class="ov"><h4>{esc(it.get("title"))}</h4>'
            f'{"<small>"+esc(it["desc"])+"</small>" if it.get("desc") else ""}</span></div>')

PER_ROW = {"strip": 4, "grid": 3, "wide": 2, "bento": 3, "mason": 3}
label = lambda c: (c.get("tab") or c["name"].rstrip(".")) + (f" {len(c['items'])}" if c["items"] else "")
LAB = {"All": "all", **{label(c): c["id"] for c in CATS}}

with st.container(key="sec-work"):
    md('<a id="work"></a><span class="tc">00:03</span><div class="h2">Selected work</div>'
       '<p class="lead">Tap any project to play or enlarge it. Videos load only when opened, so the page stays fast.</p>')
    with st.container(key="filters"):
        sel = st.pills("Filter", list(LAB), default="All", label_visibility="collapsed") or "All"
    want = LAB[sel]
    for c in CATS:
        if want != "all" and c["id"] != want: continue
        md(f'<div class="cat-h">{c["name"]}</div><p class="sub">{c["sub"]}</p>')
        if not c["items"]:
            md(f'<div class="card empty" style="--r:{c["ratio"]};max-width:420px"><div><b>Add your first project</b>Placeholder only. Edit CATS → {c["id"]}.</div></div>')
            continue
        n = PER_ROW[c["layout"]]
        for r in range(0, len(c["items"]), n):
            cols = st.columns(n, gap="medium")
            for j, it in enumerate(c["items"][r:r + n]):
                with cols[j]:
                    md(card_html(it, c))
                    with st.container(key=f"open-{slug(c['id'])}-{r+j}"):
                        if st.button("▶ PLAY" if it.get("video") else "VIEW", key=f"b-{slug(c['id'])}-{r+j}", use_container_width=True):
                            open_item(it)

# ---------- skills / experience / education ----------
def timeline(items, name):
    if not items: return f'<p class="note">Add entries in CONFIG["{name}"]. Empty entries stay hidden.</p>'
    return '<div class="tl">' + "".join(
        f'<div class="e"><span class="d">{esc(e.get("date"))}</span><h4>{esc(e.get("title"))}</h4><p class="note">{esc(e.get("org"))}</p>'
        f'<p style="color:var(--t2);font-size:14px">{esc(e.get("desc"))}</p></div>' for e in items) + '</div>'

with st.container(key="sec-skills"):
    md('<a id="skills"></a><span class="tc">00:04</span><div class="h2">My creative toolkit</div>')
    groups = list(CONFIG["skills"].items())
    for r in range(0, len(groups), 3):
        cols = st.columns(3, gap="medium")
        for j, (g, arr) in enumerate(groups[r:r + 3]):
            with cols[j], st.container(key=f"glass-sk{r+j}"):
                body = ('<div class="chips">' + "".join(f'<span class="chip">{esc(x)}</span>' for x in arr) + '</div>' if arr
                        else f'<p class="note">Add tools in CONFIG["skills"]["{g}"]</p>')
                md(f'<div class="sk-h">{g}</div>{body}')
    a, b = st.columns(2, gap="large")
    with a: md('<div class="two-h">Experience</div>' + timeline(CONFIG["experience"], "experience"))
    with b: md('<div class="two-h">Education</div>' + timeline(CONFIG["education"], "education"))

# ---------- contact ----------
with st.container(key="sec-contact"):
    md('<a id="contact"></a>')
    left, right = st.columns(2, gap="large")
    with left:
        phone = ('<span><b>Phone</b> &nbsp;<a href="tel:+919163176197">+91 91631 76197</a></span>' if CONFIG["showPhone"] else "")
        md('<span class="tc">00:05</span><div class="h2">Let\'s create something great.</div>'
           '<p class="lead">Have a creative idea or a project in mind? Let\'s connect and explore what we can create together.</p>'
           f'<div class="ci"><span><b>Instagram</b> &nbsp;_mezan•_•sky_</span><span><b>Location</b> &nbsp;Kolkata, West Bengal, India</span>{phone}</div>'
           f'<div class="row"><a class="btn p" href="#cform">CONTACT ME</a><a class="btn" href="{esc(IG)}" target="_blank" rel="noopener">INSTAGRAM</a><a class="btn" href="#work">VIEW MY WORK</a></div>')
    with right:
        md('<a id="cform"></a>')
        with st.form("cform", border=False):
            name = st.text_input("NAME")
            email = st.text_input("EMAIL")
            ptype = st.selectbox("PROJECT TYPE", ["Reels & short-form video editing", "Motion graphics", "Thumbnail", "Documentary", "UGC ad",
                                                  "Product ad", "AI model visuals", "Invitation card", "Other"])
            msg = st.text_area("MESSAGE", height=120)
            sent = st.form_submit_button("SEND MESSAGE", type="primary")
        if sent:
            if not (name and email and msg):
                md('<div style="font-size:13px;color:var(--champ)">Please fill in name, email and message.</div>')
            elif not CONFIG["formEndpoint"]:
                md('<div style="font-size:13px;color:var(--champ)">Form is not connected yet. Please message me on Instagram.</div>')
            else:
                try:
                    r = requests.post(CONFIG["formEndpoint"], data={"name": name, "email": email, "type": ptype, "message": msg},
                                      headers={"Accept": "application/json"}, timeout=10)
                    r.raise_for_status()
                    md('<div style="font-size:13px;color:var(--cyan)">Message sent. Thank you!</div>')
                except Exception:
                    md('<div style="font-size:13px;color:var(--champ)">Could not send. Please try Instagram instead.</div>')

# ---------- footer ----------
with st.container(key="sec-foot"):
    md('<div class="ft"><div><b style="font:400 24px var(--hd);letter-spacing:.04em;color:var(--t1)">MEZAN MALLIK</b><p>CREATIVITY MEETS TECHNOLOGY.</p><p>Kolkata, West Bengal, India</p></div>'
       '<div class="fl">' + "".join(f'<a href="#{i}">{n}</a>' for i, n in NAV) + f'<a href="{esc(IG)}" target="_blank" rel="noopener">Instagram</a></div></div>'
       f'<div class="cp">© {datetime.date.today().year} Md. Mezan Mallik. All rights reserved.</div>')

# debug helper: open  your-app-url/?debug=1  to see which files could not be found
if st.query_params.get("debug"):
    st.warning("Missing files: " + (", ".join(sorted(MISSING)) or "none"))
