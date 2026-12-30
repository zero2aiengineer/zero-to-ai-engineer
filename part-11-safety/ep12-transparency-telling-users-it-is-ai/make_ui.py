"""Render the helper's chat window (helper.render_chat) to chat_ui.png with
headless Chrome, locally (file:// page, no network). The reply text is a
hand-written example reply from stub.py."""
import pathlib, subprocess, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from helper import Ctx, chat_reply, render_chat

CSS = """body{margin:0;background:#e9edf3;font:22px/1.4 -apple-system,Helvetica,Arial,sans-serif}
.chat{width:1100px;margin:24px;background:#fff;border-radius:16px;overflow:hidden;
box-shadow:0 6px 24px #0002}
header{background:#22385e;color:#fff;padding:18px 24px;font-weight:600;font-size:26px}
.badge{background:#f0c878;color:#22385e;border-radius:999px;padding:4px 14px;
font-size:18px;margin-left:12px;vertical-align:middle}
.msg{padding:14px 24px 4px}.msg p{margin:4px 0 0;background:#f1f4f8;border-radius:12px;
padding:12px 16px;display:inline-block;max-width:900px}
.tag{display:block;font-size:16px;color:#5a6b85;font-weight:600;text-transform:uppercase;letter-spacing:.06em}
.you{text-align:right}.you p{background:#dbe8ff}
button{margin:18px 24px 24px;padding:12px 22px;font-size:20px;border:2px solid #22385e;
background:#fff;color:#22385e;border-radius:10px;font-weight:600}"""

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def build(out="chat_ui.png"):
    you = {"label": "You", "text": "Is BK-1001 on its way?"}
    first = chat_reply(Ctx(first=True))
    html = render_chat([you, first]).replace('<div class="msg"><span class="tag">You',
                                              '<div class="msg you"><span class="tag">You')
    page = HERE / "chat_ui.html"
    page.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style>{html}")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--no-first-run", "--force-device-scale-factor=1",
                    f"--screenshot={HERE / out}", "--window-size=1148,420",
                    page.as_uri()], check=True, capture_output=True, timeout=60)
    return out


if __name__ == "__main__":
    print(build())
