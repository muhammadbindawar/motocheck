# MotoCheck - Motorcycle Pre-Ride Inspection and Fault Checklist

A mobile app that helps riders check their motorcycle in about two minutes before every ride, tells them whether the bike is safe to ride, keeps a history of checks, and has an **AI Mechanic** (Google Gemini) that explains faults and problems in **English or Roman Urdu**.

> Generative AI Term Project - BSCBM 1E, Superior University
> **Muhammad Bin Dawar** (SU92-BSCBM-F26-256)

## Screenshots

| Home | Checklist | Result | AI Mechanic | History |
|---|---|---|---|---|
| ![](screenshots/1_home.png) | ![](screenshots/2_checklist.png) | ![](screenshots/3_result.png) | ![](screenshots/4_ai_mechanic.png) | ![](screenshots/5_history.png) |

## Features

- **24-point pre-ride checklist** in 6 groups (based on the T-CLOCS method): Tyres & Wheels, Controls, Lights & Electrics, Oil & Fluids, Chain & Chassis, Stands & Safety Gear.
- Every item can be marked **OK / Fault / N/A**, with a note for faults.
- Each item has a severity (Critical / Major / Minor), so the app gives a **ride verdict**:
  - Critical fault: **NOT SAFE - Do not ride**
  - Major fault: **Ride with caution**
  - Minor faults only: **Safe to ride (minor issues)**
  - No faults: **Safe to ride**
- **History** of all inspections, saved on the phone (works offline).
- **AI Mechanic (Generative AI):** sends the faults and the rider's question to Google Gemini and shows likely causes, safe home checks and when to visit a mechanic.
- **Offline fallback:** with no internet or no API key, built-in tips still answer (it understands words like *start nahi*, *awaz*, *dhuan*).
- Bike profile (name/model and registration number).

## Tech stack

| Part | Tool |
|---|---|
| Language | Python 3.10+ |
| Mobile UI | [Flet](https://flet.dev) (Python framework built on Flutter) |
| Generative AI | Google Gemini API (`gemini-3.5-flash-lite` by default) |
| Storage | JSON file in the app's private folder |
| Tests | pytest |

## Project structure

```
motocheck/
├── src/
│   ├── main.py            # App screens: Home, Inspect, History, AI Mechanic, Settings
│   ├── checklist_data.py  # The 24 checklist items (how to check, severity, fix tip)
│   ├── inspection.py      # Logic: count progress, list faults, decide the ride verdict
│   ├── storage.py         # Save/load bike, settings and history (JSON)
│   ├── ai_mechanic.py     # Gemini API call + prompt + offline tips
│   └── assets/icon.svg    # App icon
├── tests/test_logic.py    # Automatic tests for the logic
├── screenshots/           # App screenshots for GitHub / LinkedIn
├── setup.bat / run_app.bat  # One-click setup and run on Windows
├── pyproject.toml         # Project settings (used by `flet build apk`)
├── requirements.txt       # Python packages
└── README.md
```

## How to run

### Quick start on Windows
1. Double-click **`setup.bat`**. It creates a virtual environment, installs the packages and runs the tests.
2. Double-click **`run_app.bat`** to open the app.

### 1. Install (manual way)
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```

### 2. Run on your PC
```bash
flet run
```

### 3. Run on your Android phone
1. Install the **Flet** app from the Google Play Store.
2. Connect the phone and PC to the same Wi-Fi.
3. Run `flet run --android` and scan the QR code with the Flet app.

### 4. Run the tests
```bash
pytest
```

### 5. Build an APK (optional)
```bash
flet build apk
```
The APK will be in `build/apk/`. The first build downloads Flutter and the Android SDK, so it takes a while.

## Turning on the AI Mechanic

1. Go to [Google AI Studio](https://aistudio.google.com) and create a free API key.
2. In the app, tap the settings icon, paste the key and tap **Save**.
3. Open **AI Mechanic**, type a problem (or use faults from your last inspection) and tap **Ask AI Mechanic**.

The key is saved only on the device, never inside this project folder. If a model name stops working, change it in Settings to a current model from the [Gemini models page](https://ai.google.dev/gemini-api/docs/models).

## Safety note

This app is a helper, not a replacement for a mechanic. AI answers can be wrong. For brakes, tyres, steering, throttle or fuel leaks, always get the bike checked properly before riding.
