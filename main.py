from detection import detect_traffic
from signals import suggest_signal_timings
from routes import suggest_alternate_route
from pathlib import Path
import sys

# Preferred video name (older code used 'traffic_video.mp4' which may not exist).
preferred = Path('traffic_video.mp4')
fallbacks = [Path('video01.mp4'), Path('uploads/video01.mp4')]

def find_video():
    if preferred.exists():
        return preferred
    for p in fallbacks:
        if p.exists():
            return p
    return None

video_path = find_video()
if video_path is None:
    print("No video file found. Tried:", preferred, *fallbacks)
    sys.exit(1)

print(f"Using video: {video_path}")

# run detection in non-GUI mode (show_window=False) so it works in headless terminals
congestion, accident, vehicle_count = detect_traffic(str(video_path), show_window=False)

if congestion or accident:
    print("Issue detected! Suggesting fixes...")
    timings = suggest_signal_timings(vehicle_count)
    print("Suggested signal timings:", timings)
    suggest_alternate_route(congested=congestion)
else:
    print("No issues detected.")