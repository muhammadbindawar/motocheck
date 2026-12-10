"""
ai_mechanic.py
--------------
The Generative AI part of the project.

1. ONLINE mode  - sends the rider's problem + faults from the checklist to
                  Google Gemini (free API key from https://aistudio.google.com)
                  and gets back a mechanic-style explanation.
2. OFFLINE mode - if there is no internet or no API key, the app still helps
                  by using built-in tips (keyword matching, English + Roman Urdu
                  words like "awaz", "dhuan", "start nahi").

Only the Python standard library is used for the API call (urllib), so the app
stays light and builds easily as an Android APK.
"""

import json
import re
import ssl
import urllib.error
import urllib.request

from checklist_data import ITEMS_BY_ID, SEVERITY_INFO

API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

SYSTEM_PROMPT = (
    "You are 'MotoCheck AI Mechanic', a friendly and experienced motorcycle mechanic "
    "in Pakistan. You know common bikes like Honda CD70, Honda CG125, Yamaha YBR and "
    "Suzuki GD110. Give short, practical answers that a normal rider can follow. "
    "Use small headings and bullet points. For each problem give: (1) likely causes, "
    "(2) simple and safe checks the rider can do at home, (3) when they must go to a "
    "mechanic. Never tell the rider it is okay to ride with a brake, tyre, steering, "
    "throttle or fuel-leak problem. If you are not sure, say so honestly."
)

LANGUAGE_RULES = {
    "English": "Reply in simple English.",
    "Roman Urdu": "Reply in Roman Urdu (Urdu written with English letters). "
                  "Do not use Urdu script or Hindi script.",
}

# ---------------------------------------------------------------------------
# Offline knowledge base (used when there is no API key or no internet)
# ---------------------------------------------------------------------------
OFFLINE_TIPS = [
    {
        "keywords": ["start", "starting", "kick", "self", "start nahi", "start nhi"],
        "title": "Bike not starting",
        "tips": [
            "Check there is petrol and the fuel tap is ON (or RESERVE).",
            "Make sure the engine kill switch is in the RUN position.",
            "On a cold morning use the choke, then turn it off after the engine warms up.",
            "Clean or replace the spark plug - a black or wet plug is a common cause.",
            "For self-start bikes, a weak battery clicks but does not crank - try the kick.",
        ],
    },
    {
        "keywords": ["idle", "band", "bujh", "dies", "switch off", "off ho"],
        "title": "Engine dies at idle / signal",
        "tips": [
            "The idle speed screw on the carburettor may need a small adjustment.",
            "A dirty air filter or carburettor makes the idle unstable - get them cleaned.",
            "Check the spark plug gap and condition.",
        ],
    },
    {
        "keywords": ["mileage", "average", "petrol", "fuel"],
        "title": "Poor mileage / high petrol use",
        "tips": [
            "Low tyre pressure and a tight or dry chain waste petrol - fix them first.",
            "A dirty air filter makes the engine run rich (more petrol).",
            "Check that the brakes are not rubbing (wheel should spin freely).",
            "Get the carburettor tuned and avoid hard acceleration.",
        ],
    },
    {
        "keywords": ["noise", "awaz", "sound", "khat", "tak tak", "rattle"],
        "title": "Strange noise",
        "tips": [
            "A slapping or grinding noise near the rear wheel is usually a loose or dry chain.",
            "A ticking sound from the engine top can be tappet (valve clearance) noise.",
            "Rattling at certain speeds is often a loose panel, chain cover or silencer bolt.",
            "A humming noise that changes with speed can be a worn wheel bearing.",
        ],
    },
    {
        "keywords": ["smoke", "dhuan", "dhuwan", "dhoowan"],
        "title": "Smoke from the silencer",
        "tips": [
            "Thin white vapour on a cold morning that goes away is usually normal.",
            "Blue/grey smoke means engine oil is burning (piston rings or valve seals) - see a mechanic.",
            "Black smoke means too much petrol - clean the air filter and tune the carburettor.",
        ],
    },
    {
        "keywords": ["brake", "break", "brakes"],
        "title": "Brake problem",
        "tips": [
            "Do not ride with weak brakes.",
            "Drum brakes: adjust the brake nut; worn shoes must be replaced.",
            "Disc brakes: a soft (spongy) lever can mean air in the fluid or low fluid.",
            "Squeaking can come from dust or worn pads/shoes - get them cleaned or changed.",
        ],
    },
    {
        "keywords": ["chain", "sprocket"],
        "title": "Chain problem",
        "tips": [
            "Adjust the chain so it moves up and down a little in the middle.",
            "Clean and oil the chain regularly, especially after rain.",
            "If the chain keeps getting loose, replace the chain and sprockets as a set.",
        ],
    },
    {
        "keywords": ["battery", "light", "bulb", "horn", "indicator", "current"],
        "title": "Electrical problem",
        "tips": [
            "Check the fuse and battery terminals first - most problems start there.",
            "If lights get dim at idle, the battery may be weak or not charging.",
            "Blown bulbs again and again can mean a voltage regulator fault.",
        ],
    },
    {
        "keywords": ["heat", "garam", "overheat", "hot"],
        "title": "Engine getting too hot",
        "tips": [
            "Check the engine oil level and change old oil.",
            "Long idling in traffic heats air-cooled engines - switch off at long signals.",
            "A lean carburettor setting can overheat the engine - get it tuned.",
        ],
    },
    {
        "keywords": ["puncture", "pancture", "tyre", "tire", "tube", "hawa"],
        "title": "Tyre / puncture",
        "tips": [
            "Check the tyre for nails or glass before fixing the tube.",
            "A tyre that loses air slowly may have a leaking valve.",
            "Replace tyres with very little tread - they slip easily on wet roads.",
        ],
    },
    {
        "keywords": ["gear", "clutch"],
        "title": "Gear or clutch problem",
        "tips": [
            "Adjust the clutch cable free play.",
            "Hard gear changes often improve after an engine oil change.",
            "If the engine revs but the bike does not speed up, the clutch is slipping - see a mechanic.",
        ],
    },
    {
        "keywords": ["pickup", "power", "slow", "weak", "dum"],
        "title": "Low pickup / power",
        "tips": [
            "Clean the air filter and check the spark plug.",
            "Check that the brakes are not dragging and the chain is not too tight.",
            "A slipping clutch or a choked silencer also reduces power.",
        ],
    },
]

SAFETY_NOTE = (
    "\n\n---\n*AI and built-in tips can be wrong. For brakes, tyres, steering, "
    "throttle or fuel leaks, always get a proper mechanic to check before riding.*"
)


class AIError(Exception):
    """Friendly error we can show to the user."""


# ---------------------------------------------------------------------------
# Prompt building
# ---------------------------------------------------------------------------
def faults_to_text(faults):
    if not faults:
        return "No faults were found in the last inspection."
    lines = []
    for f in faults:
        line = f"- {f['title']} ({SEVERITY_INFO[f['severity']]['label']})"
        if f.get("note"):
            line += f": rider's note - {f['note']}"
        lines.append(line)
    return "\n".join(lines)


def build_prompt(question, faults, bike_name="", language="English"):
    parts = [LANGUAGE_RULES.get(language, LANGUAGE_RULES["English"])]
    if bike_name:
        parts.append(f"Bike: {bike_name}")
    if faults:
        parts.append("Faults found in today's pre-ride inspection:\n" + faults_to_text(faults))
    if question:
        parts.append(f"Rider's question / problem: {question}")
    if not question and faults:
        parts.append("Explain each fault, what may cause it, and whether it is safe to ride.")
    return "\n\n".join(parts)


# ---------------------------------------------------------------------------
# Online: Google Gemini
# ---------------------------------------------------------------------------
def _ssl_context():
    """Use certifi's certificates if available (needed on some Android builds)."""
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def ask_gemini(prompt, api_key, model, timeout=45):
    body = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.4},
    }
    request = urllib.request.Request(
        API_URL.format(model=model.strip()),
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key.strip()},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout, context=_ssl_context()) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = ""
        try:
            detail = json.loads(e.read().decode("utf-8"))["error"]["message"]
        except Exception:
            pass
        if e.code in (400, 401, 403):
            raise AIError(f"API key or model name problem ({e.code}). {detail}".strip())
        if e.code == 429:
            raise AIError("Free AI limit reached for now. Try again in a minute.")
        raise AIError(f"AI server error ({e.code}). {detail}".strip())
    except (urllib.error.URLError, TimeoutError, OSError):
        raise AIError("No internet connection (or the AI server did not answer).")

    try:
        parts = data["candidates"][0]["content"]["parts"]
        text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
    except (KeyError, IndexError):
        raise AIError("The AI did not return an answer. Try asking in a different way.")
    if not text.strip():
        raise AIError("The AI returned an empty answer.")
    return text.strip()


# ---------------------------------------------------------------------------
# Offline: built-in tips
# ---------------------------------------------------------------------------
def _matches(text, keyword):
    return re.search(r"\b" + re.escape(keyword) + r"\b", text) is not None


def offline_advice(question, faults):
    sections = ["## Built-in mechanic tips (offline)"]

    for f in faults:
        item = ITEMS_BY_ID.get(f["id"])
        if not item:
            continue
        sev = SEVERITY_INFO[f["severity"]]
        block = f"### {f['title']} - {sev['label']}\n- {item['tip']}\n- *{sev['meaning']}.*"
        if f.get("note"):
            block += f"\n- Your note: {f['note']}"
        sections.append(block)

    question_text = (question or "").lower()
    matched = [t for t in OFFLINE_TIPS if any(_matches(question_text, k) for k in t["keywords"])]
    for topic in matched:
        sections.append(f"### {topic['title']}\n" + "\n".join(f"- {tip}" for tip in topic["tips"]))

    if question_text.strip() and not matched:
        sections.append(
            "I could not match your problem with my offline tips. Try words like "
            "*start, noise, smoke, mileage, brake, chain, battery, gear* - or add a free "
            "Gemini API key in Settings for smart AI answers."
        )
    if len(sections) == 1:
        sections.append("Describe a problem or run an inspection first, then ask again.")
    return "\n\n".join(sections)


# ---------------------------------------------------------------------------
# Main entry point used by the app
# ---------------------------------------------------------------------------
def get_advice(question, faults, bike_name, settings):
    """
    Returns (markdown_text, source) where source is "gemini" or "offline".
    Never raises - if Gemini fails we fall back to offline tips.
    """
    api_key = (settings.get("api_key") or "").strip()
    if api_key:
        prompt = build_prompt(question, faults, bike_name, settings.get("language", "English"))
        try:
            answer = ask_gemini(prompt, api_key, settings.get("model") or "gemini-3.5-flash-lite")
            return answer + SAFETY_NOTE, "gemini"
        except AIError as err:
            note = f"> **AI not available:** {err}\n> Showing built-in tips instead.\n\n"
            return note + offline_advice(question, faults) + SAFETY_NOTE, "offline"
    return offline_advice(question, faults) + SAFETY_NOTE, "offline"
