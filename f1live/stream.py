import os
import time
import subprocess
from datetime import datetime, timezone
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading

STREAM_KEY = os.environ.get("STREAM_KEY", "0we5-7jws-t5ur-4h64-9htb")
RTMP_URL = f"rtmp://https://youtube.com{0we5-7jws-t5ur-4h64-9htb}"

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"24/7 F1 Countdown Stream is Running!")

def run_web():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()

threading.Thread(target=run_web, daemon=True).start()

def get_countdown_text():
    now = datetime.now(timezone.utc)
    year = now.year
    # 14 Mart 15:00 UTC = 18:00 TR Saati
    target = datetime(year, 3, 14, 15, 0, 0, tzinfo=timezone.utc)
    if now >= target:
        target = datetime(year + 1, 3, 14, 15, 0, 0, tzinfo=timezone.utc)
    
    diff = target - now
    days = diff.days
    hours, rem = divmod(diff.seconds, 3600)
    minutes, seconds = divmod(rem, 60)
    
    utc_str = now.strftime("%H:%M:%S UTC")
    return f"LIGHTS OUT IN\n\n{days:02d}D  {hours:02d}H  {minutes:02d}M  {seconds:02d}S\n\nTARGET: MARCH 14 - 15:00 UTC\nCURRENT TIME: {utc_str}"

def update_text_file():
    while True:
        with open("/tmp/countdown.txt", "w") as f:
            f.write(get_countdown_text())
        time.sleep(1)

threading.Thread(target=update_text_file, daemon=True).start()
time.sleep(2)

ffmpeg_cmd = [
    "ffmpeg",
    "-re",
    "-f", "lavfi", "-i", "color=c=#0b0b0e:s=1280x720:r=15",
    "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
    "-vf", "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:textfile=/tmp/countdown.txt:reload=1:fontcolor=white:fontsize=48:x=(w-text_w)/2:y=(h-text_h)/2:line_spacing=15",
    "-c:v", "libx264", "-preset", "ultrafast", "-b:v", "1500k", "-maxrate", "1500k", "-bufsize", "3000k", "-pix_fmt", "yuv420p", "-g", "30",
    "-c:a", "aac", "-b:a", "128k",
    "-f", "flv", RTMP_URL
]

while True:
    if STREAM_KEY:
        subprocess.run(ffmpeg_cmd)
    time.sleep(5)
