# 🧠 Context-Aware Adaptive Memory Solution for Mobile Agentic Systems

> AI-powered smart memory manager for smartphones that predicts user behavior and dynamically optimizes RAM allocation, caching, and app preloading.

---

## 📌 Problem Statement

Modern on-device agentic systems face critical memory limitations. This project delivers a **Context-Aware, Adaptive Memory Management System** that:

- Understands the user's current context
- Predicts the next likely app/task
- Allocates memory intelligently
- Reduces app reload lag and memory thrashing

---

## 🏗️ Architecture

```
User Activity Data (Real ADB / Synthetic)
        ↓
Context Detection Engine
        ↓
Prediction Model (Markov Chain / LSTM-inspired)
        ↓
Smart Memory Manager
        ↓
RAM Allocation + App Preloading + Adaptive Cache Control
```

---

## 📂 Project Structure

```
project/
├── parse_usage.py          ← ADB data parser (extracts real phone usage)
├── app_frequency.csv       ← Per-app frequency, recency & priority scores
├── app_sequences.csv       ← Ordered app-switch event sequence
├── transition_matrix.json  ← Markov chain transition probabilities
└── README.md
```

---

## 📊 Real Data Collection (from Android device)

Data was collected directly from an Android device using ADB:

```bash
# Connect phone via USB (USB Debugging enabled)
adb devices

# Dump usage stats
adb shell dumpsys usagestats > raw_usage.txt

# Parse with our script
python parse_usage.py
```

### What gets extracted:
| Field | Description |
|-------|-------------|
| `launch_count` | How many times each app was opened |
| `last_used` | Timestamp of last foreground use |
| `recency_score` | 0–1 score based on how recently app was used |
| `frequency_score` | Normalized launch frequency |
| `priority_score` | `0.6 × frequency + 0.4 × recency` |

---

## 🔮 Prediction Engine (Markov Chain)

The `transition_matrix.json` captures real app-switching probabilities:

```json
"Instagram": {
  "WhatsApp": 0.26,
  "Snapchat": 0.26,
  "Googlequicksearchbox": 0.09
},
"WhatsApp": {
  "Instagram": 0.36,
  "Browser": 0.12,
  "Dialer": 0.08
}
```

**Prediction logic:**
- Given the current app, look up the highest probability next app
- Pre-load that app into memory cache before the user opens it
- Result: instant launch instead of cold start

---

## 🎯 Target KPIs

| KPI | Target |
|-----|--------|
| App Load Time Improvement | ≥ 20% |
| App Launch Time Improvement | ≥ 10% |
| Memory Thrashing Reduction | ≥ 50% |
| Prediction Accuracy | ≥ 75% |
| Cache Hit Rate | ≥ 85% |
| Memory Utilization Efficiency | ≥ 30% improvement |

---

## 🧪 Real Usage Stats (from device)

- **Total app-switch events captured:** 185
- **Unique user apps detected:** 39
- **Markov transition matrix size:** 38 × 38

**Top apps by priority score:**
| App | Launches | Priority |
|-----|----------|----------|
| Instagram | 35 | 1.0000 |
| WhatsApp | 25 | 0.8286 |
| Snapchat | 18 | 0.7086 |
| Gmail | 9 | 0.5543 |
| YouTube | 9 | 0.5543 |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Data Collection | Android ADB + `dumpsys usagestats` |
| Data Parsing | Python 3 |
| Prediction Engine | Markov Chain (transition matrix) |
| ML Extension | LSTM / Transformer (planned) |
| Visualization | Dashboard (HTML/CSS/JS + Chart.js) |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.x
- Android device with USB Debugging enabled
- ADB (Android Debug Bridge)

### Steps
```bash
# 1. Clone the repo
git clone https://github.com/keerthivasan360/project.git
cd project

# 2. Connect your phone and dump usage data
adb shell dumpsys usagestats > raw_usage.txt

# 3. Parse the data
python parse_usage.py

# 4. Outputs: app_frequency.csv, app_sequences.csv, transition_matrix.json
```

---

## 👥 Team

Built for the **Context-Aware Adaptive Memory Hackathon** challenge.

---

## 📄 License

MIT License
