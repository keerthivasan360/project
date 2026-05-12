"""
parse_usage.py  v3
Handles ADB line-wrapped output where one event spans multiple lines.
Joins continuation lines before parsing.
"""

import re, csv, json, sys
from collections import defaultdict
from datetime import datetime

# Force UTF-8 output to avoid Windows cp1252 emoji errors
sys.stdout.reconfigure(encoding="utf-8")

RAW_FILE = "raw_usage.txt"

SKIP_PREFIXES = [
    "com.android.launcher", "com.android.systemui", "android",
    "com.google.android.gms", "com.google.android.gsf",
    "com.qualcomm", "com.mediatek", "com.qti",
]

KNOWN_APPS = {
    "com.whatsapp":                          "WhatsApp",
    "com.instagram.android":                 "Instagram",
    "com.google.android.youtube":            "YouTube",
    "com.spotify.music":                     "Spotify",
    "com.snapchat.android":                  "Snapchat",
    "com.facebook.katana":                   "Facebook",
    "com.twitter.android":                   "Twitter/X",
    "com.netflix.mediaclient":               "Netflix",
    "in.startv.hotstar":                     "Hotstar",
    "com.google.android.apps.maps":          "Google Maps",
    "com.google.android.gm":                 "Gmail",
    "com.microsoft.teams":                   "Teams",
    "com.zoom.videomeetings":                "Zoom",
    "com.amazon.mShop.android.shopping":     "Amazon",
    "com.flipkart.android":                  "Flipkart",
    "net.one97.paytm":                       "Paytm",
    "com.phonepe.app":                       "PhonePe",
    "com.google.android.apps.photos":        "Google Photos",
    "com.android.chrome":                    "Chrome",
    "com.google.android.dialer":             "Phone",
    "com.telegram.messenger":                "Telegram",
    "org.telegram.messenger":                "Telegram",
    "com.truecaller":                        "Truecaller",
    "com.linkedin.android":                  "LinkedIn",
    "in.swiggy.android":                     "Swiggy",
    "app.zomato":                            "Zomato",
    "com.google.android.apps.classroom":     "Classroom",
    "com.duolingo":                          "Duolingo",
    "com.pubg.imobile":                      "PUBG Mobile",
    "com.google.android.apps.youtube.music": "YouTube Music",
    "com.google.android.keep":               "Google Keep",
    "com.google.android.calendar":           "Google Calendar",
    "com.google.android.apps.meet":          "Google Meet",
    "com.google.android.apps.docs":          "Google Docs",
    "com.microsoft.office.word":             "MS Word",
    "com.microsoft.office.excel":            "MS Excel",
    "com.microsoft.office.outlook":          "Outlook",
    "com.samsung.android.messaging":         "Messages",
    "com.samsung.android.dialer":            "Phone",
    "com.samsung.android.contacts":          "Contacts",
    "com.google.android.apps.nbu.files":     "Files",
    "com.adobe.reader":                      "Adobe PDF",
    "com.microsoft.office.onenote":          "OneNote",
    "com.ubercab":                           "Uber",
    "com.ola.client":                        "Ola",
}

def is_user_app(pkg):
    for prefix in SKIP_PREFIXES:
        if pkg == prefix or pkg.startswith(prefix + ".") or pkg.startswith(prefix):
            return False
    return True

def friendly(pkg):
    if pkg in KNOWN_APPS:
        return KNOWN_APPS[pkg]
    parts = pkg.split(".")
    for p in reversed(parts):
        if p not in ("android","app","com","org","in","io","net","mobile","client","www"):
            return p.capitalize()
    return pkg

# ── Step 1: Read and join wrapped lines ──────────────────────────────────────
print("Reading raw_usage.txt ...")
with open(RAW_FILE, "r", encoding="utf-16", errors="ignore") as f:
    raw = f.read()

# Each event starts with time="..."
# Join continuation lines: a line that doesn't start with 'time=' is a continuation
lines = raw.splitlines()
joined_events = []
current = ""
for line in lines:
    stripped = line.strip()
    if stripped.startswith('time="'):
        if current:
            joined_events.append(current)
        current = stripped
    elif current and stripped:
        current += " " + stripped
if current:
    joined_events.append(current)

print(f"  Total joined event lines: {len(joined_events)}")

# ── Step 2: Extract ACTIVITY_RESUMED events ───────────────────────────────────
EVENT_RE = re.compile(
    r'time="(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})"\s+type=ACTIVITY_RESUMED\s+package=([\w.]+)'
)

events = []
for line in joined_events:
    m = EVENT_RE.search(line)
    if m:
        dt  = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S")
        pkg = m.group(2)
        if is_user_app(pkg):
            events.append((dt, pkg))

events.sort(key=lambda x: x[0])
print(f"  User ACTIVITY_RESUMED events: {len(events)}")

# ── Step 3: Build sequence (no consecutive repeats) ───────────────────────────
sequence = []
prev = None
for dt, pkg in events:
    if pkg != prev:
        h = dt.hour
        tod = ("morning" if 5<=h<12 else "afternoon" if 12<=h<17
               else "evening" if 17<=h<21 else "night")
        sequence.append({
            "datetime":    dt.strftime("%Y-%m-%d %H:%M:%S"),
            "package":     pkg,
            "app_name":    friendly(pkg),
            "hour":        h,
            "time_of_day": tod,
            "day_of_week": dt.strftime("%A"),
        })
        prev = pkg

print(f"  Unique app-switch events: {len(sequence)}")

# ── Step 4: Frequency stats ───────────────────────────────────────────────────
launch_count = defaultdict(int)
last_seen    = {}
for ev in sequence:
    pkg = ev["package"]
    launch_count[pkg] += 1
    last_seen[pkg] = ev["datetime"]

now = datetime.now()
max_count = max(launch_count.values()) if launch_count else 1

freq_rows = []
for pkg, count in launch_count.items():
    last_dt  = datetime.strptime(last_seen[pkg], "%Y-%m-%d %H:%M:%S")
    days_ago = max(0, (now - last_dt).days)
    recency  = round(max(0.0, 1 - days_ago / 30), 4)
    freq_sc  = round(count / max_count, 4)
    priority = round(0.6 * freq_sc + 0.4 * recency, 4)
    freq_rows.append({
        "package":         pkg,
        "app_name":        friendly(pkg),
        "launch_count":    count,
        "last_used":       last_seen[pkg],
        "days_since_use":  days_ago,
        "recency_score":   recency,
        "frequency_score": freq_sc,
        "priority_score":  priority,
    })

freq_rows.sort(key=lambda x: -x["priority_score"])

# ── Step 5: Transition matrix ─────────────────────────────────────────────────
transitions = defaultdict(lambda: defaultdict(int))
for i in range(len(sequence) - 1):
    a = sequence[i]["app_name"]
    b = sequence[i+1]["app_name"]
    transitions[a][b] += 1

transition_probs = {}
for app, nexts in transitions.items():
    total = sum(nexts.values())
    transition_probs[app] = {
        nxt: round(cnt/total, 4)
        for nxt, cnt in sorted(nexts.items(), key=lambda x: -x[1])
    }

# ── Step 6: Save CSVs ─────────────────────────────────────────────────────────
if freq_rows:
    with open("app_frequency.csv","w",newline="",encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=freq_rows[0].keys())
        w.writeheader(); w.writerows(freq_rows)
    print(f"[OK] app_frequency.csv     -- {len(freq_rows)} apps")
else:
    print("[!!] No frequency data extracted")

if sequence:
    with open("app_sequences.csv","w",newline="",encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=sequence[0].keys())
        w.writeheader(); w.writerows(sequence)
    print(f"[OK] app_sequences.csv     -- {len(sequence)} events")

with open("transition_matrix.json","w",encoding="utf-8") as f:
    json.dump(transition_probs, f, indent=2)
print(f"[OK] transition_matrix.json-- {len(transition_probs)} apps")

# ── Step 7: Summary ───────────────────────────────────────────────────────────
print("\n" + "="*62)
print("TOP 15 APPS  (60% frequency + 40% recency = priority score)")
print("="*62)
print(f"{'App':<22} {'Launches':>8}  {'Last Used':<20} {'Priority':>8}")
print("-"*62)
for r in freq_rows[:15]:
    print(f"{r['app_name']:<22} {r['launch_count']:>8}  {r['last_used']:<20} {r['priority_score']:>8.4f}")

print("\nLAST 20 APP SWITCHES (your real sequence):")
for s in sequence[-20:]:
    print(f"  [{s['day_of_week'][:3]} {s['time_of_day']:>9}]  {s['app_name']}")

print("\nTOP TRANSITION PROBABILITIES:")
for app, nexts in sorted(transition_probs.items(),
                          key=lambda x: -len(x[1]))[:8]:
    top3 = list(nexts.items())[:3]
    bar  = " -> ".join([f"{n}({p:.0%})" for n,p in top3])
    print(f"  {app:<22} -> {bar}")

print("\nDone! All files saved.")
