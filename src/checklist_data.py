"""
checklist_data.py
-----------------
All the pre-ride inspection items live here.

The list follows the well-known "T-CLOCS" idea used by motorcycle safety
courses (Tyres, Controls, Lights, Oil, Chassis, Stands), adapted for the
common bikes on Pakistani roads (Honda CD70, CG125, Yamaha YBR, Suzuki GD110 ...).

Every item has:
    id        - short unique key (used when saving to JSON)
    category  - which group it belongs to
    title     - what the rider sees
    how       - how to check it in under a minute
    severity  - "critical", "major" or "minor"  (decides the ride verdict)
    tip       - what to do if this item has a fault (used by the offline mechanic)
"""

CATEGORIES = [
    "Tyres & Wheels",
    "Controls",
    "Lights & Electrics",
    "Oil & Fluids",
    "Chain & Chassis",
    "Stands & Safety Gear",
]

SEVERITY_INFO = {
    "critical": {"label": "Critical", "meaning": "Do not ride until fixed"},
    "major": {"label": "Major", "meaning": "Fix soon, ride carefully"},
    "minor": {"label": "Minor", "meaning": "Okay to ride, fix when possible"},
}

CHECKLIST = [
    # ---------------- Tyres & Wheels ----------------
    {
        "id": "tyre_pressure",
        "category": "Tyres & Wheels",
        "title": "Tyre air pressure",
        "how": "Check with a gauge or press the tyre with your thumb. Compare with the "
               "pressure in your owner's manual.",
        "severity": "major",
        "tip": "Fill air to the pressure in your manual (front and rear are different). "
               "Low air makes steering heavy and can cause a puncture or a skid.",
    },
    {
        "id": "tyre_condition",
        "category": "Tyres & Wheels",
        "title": "Tyre tread, cuts and bulges",
        "how": "Look all around both tyres for worn-out tread, cuts, nails or bulges.",
        "severity": "critical",
        "tip": "A bulge, deep cut or bald tyre can burst. Replace the tyre before riding.",
    },
    {
        "id": "wheels_spokes",
        "category": "Tyres & Wheels",
        "title": "Rims and spokes",
        "how": "Spin each wheel. Look for a bent rim and tap the spokes - a loose spoke "
               "sounds dull.",
        "severity": "major",
        "tip": "Ask a mechanic to tighten or true the wheel. A bent rim causes wobble "
               "at speed.",
    },
    # ---------------- Controls ----------------
    {
        "id": "front_brake",
        "category": "Controls",
        "title": "Front brake",
        "how": "Squeeze the lever and push the bike forward. The lever should feel firm "
               "and the wheel should not roll.",
        "severity": "critical",
        "tip": "Brake shoes/pads may be worn or the cable needs adjusting. Do not ride "
               "until a mechanic fixes it.",
    },
    {
        "id": "rear_brake",
        "category": "Controls",
        "title": "Rear brake",
        "how": "Press the pedal and push the bike. The rear wheel should lock and the "
               "pedal should come back up by itself.",
        "severity": "critical",
        "tip": "Adjust the rear brake nut or replace worn brake shoes. Do not ride with "
               "a weak rear brake.",
    },
    {
        "id": "throttle",
        "category": "Controls",
        "title": "Throttle snaps back",
        "how": "Twist the throttle and let go. It must return to idle quickly in every "
               "handlebar position.",
        "severity": "critical",
        "tip": "A sticking throttle is very dangerous. Clean and oil the throttle cable "
               "or replace it.",
    },
    {
        "id": "steering",
        "category": "Controls",
        "title": "Steering moves freely",
        "how": "Turn the handle fully left and right. It should be smooth, with no "
               "tight or loose spots.",
        "severity": "critical",
        "tip": "Steering bearings may be worn or too tight. Get them checked before "
               "riding.",
    },
    {
        "id": "clutch",
        "category": "Controls",
        "title": "Clutch lever and gears",
        "how": "Pull the clutch lever - it should have a little free play. Gears "
               "should change smoothly.",
        "severity": "major",
        "tip": "Adjust the clutch cable free play. Slipping or hard gears need a "
               "mechanic.",
    },
    {
        "id": "horn",
        "category": "Controls",
        "title": "Horn",
        "how": "Press the horn button.",
        "severity": "minor",
        "tip": "Check the fuse, battery and horn wire connection.",
    },
    # ---------------- Lights & Electrics ----------------
    {
        "id": "headlight",
        "category": "Lights & Electrics",
        "title": "Headlight (high and low beam)",
        "how": "Switch on the headlight and try both beams.",
        "severity": "major",
        "tip": "Replace the bulb or check the wiring. Never ride at night without a "
               "headlight.",
    },
    {
        "id": "brake_light",
        "category": "Lights & Electrics",
        "title": "Tail light and brake light",
        "how": "Press the front and rear brake one by one and check that the brake "
               "light turns on.",
        "severity": "major",
        "tip": "Replace the bulb or fix the brake light switch so riders behind you "
               "can see you stop.",
    },
    {
        "id": "indicators",
        "category": "Lights & Electrics",
        "title": "Indicators",
        "how": "Turn on the left and right indicators.",
        "severity": "minor",
        "tip": "Replace the bulb or flasher relay. Use hand signals until it is fixed.",
    },
    {
        "id": "battery",
        "category": "Lights & Electrics",
        "title": "Battery and wiring",
        "how": "Look for loose battery terminals, white powder (corrosion) or cut wires.",
        "severity": "minor",
        "tip": "Clean and tighten the terminals. A weak battery may need charging or "
               "replacement.",
    },
    # ---------------- Oil & Fluids ----------------
    {
        "id": "engine_oil",
        "category": "Oil & Fluids",
        "title": "Engine oil level",
        "how": "Stand the bike straight on the main stand and check the dipstick or "
               "oil window.",
        "severity": "major",
        "tip": "Top up or change the oil. Low or old oil damages the engine. Change "
               "it at the interval in your manual.",
    },
    {
        "id": "fuel_leak",
        "category": "Oil & Fluids",
        "title": "No fuel or oil leaks",
        "how": "Look under the tank, fuel pipe, carburettor and engine for drips or "
               "petrol smell.",
        "severity": "critical",
        "tip": "A petrol leak can cause a fire. Replace the fuel pipe or fix the tap "
               "before riding.",
    },
    {
        "id": "brake_fluid",
        "category": "Oil & Fluids",
        "title": "Brake fluid (disc brake bikes only)",
        "how": "Check the level in the small reservoir on the handlebar. "
               "Choose N/A if your bike has drum brakes.",
        "severity": "major",
        "tip": "Top up with the correct brake fluid and check for leaks. Low fluid "
               "can mean worn pads.",
    },
    # ---------------- Chain & Chassis ----------------
    {
        "id": "chain",
        "category": "Chain & Chassis",
        "title": "Chain tension and oiling",
        "how": "Push the chain up and down in the middle. It should move a little, "
               "not too tight or too loose, and should not be dry or rusty.",
        "severity": "major",
        "tip": "Adjust the chain tension and lubricate it. A very loose chain can "
               "jump off the sprocket.",
    },
    {
        "id": "sprocket",
        "category": "Chain & Chassis",
        "title": "Sprocket teeth",
        "how": "Look at the rear sprocket teeth. Sharp, hook-shaped teeth mean wear.",
        "severity": "minor",
        "tip": "Replace the chain and sprockets together as a set.",
    },
    {
        "id": "suspension",
        "category": "Chain & Chassis",
        "title": "Front and rear suspension",
        "how": "Press down on the handle and the seat. The bike should bounce back "
               "smoothly with no oil on the fork.",
        "severity": "major",
        "tip": "Leaking fork seals or weak shocks need a mechanic. They affect "
               "braking and control.",
    },
    {
        "id": "nuts_bolts",
        "category": "Chain & Chassis",
        "title": "Axle nuts and main bolts tight",
        "how": "Check that the wheel axle nuts, handlebar and engine bolts are tight.",
        "severity": "critical",
        "tip": "Tighten all loose nuts. A loose axle nut can make a wheel come off.",
    },
    {
        "id": "mirrors",
        "category": "Chain & Chassis",
        "title": "Mirrors",
        "how": "Sit on the bike and check that you can see behind you in both mirrors.",
        "severity": "minor",
        "tip": "Adjust or tighten the mirrors. Replace broken glass.",
    },
    # ---------------- Stands & Safety Gear ----------------
    {
        "id": "side_stand",
        "category": "Stands & Safety Gear",
        "title": "Side stand and main stand springs",
        "how": "Fold the stands up. They must stay up and not hang down.",
        "severity": "major",
        "tip": "Replace a weak stand spring. A stand that drops while riding can "
               "cause a crash in a turn.",
    },
    {
        "id": "helmet",
        "category": "Stands & Safety Gear",
        "title": "Helmet (strap and visor)",
        "how": "Check that the helmet has no cracks and the chin strap locks.",
        "severity": "critical",
        "tip": "Always wear a helmet with the strap locked. Replace a cracked helmet.",
    },
    {
        "id": "documents",
        "category": "Stands & Safety Gear",
        "title": "Licence and registration papers",
        "how": "Make sure you are carrying your driving licence and bike registration.",
        "severity": "minor",
        "tip": "Keep a copy of your licence and registration with you while riding.",
    },
]

# Quick lookup: item id -> item
ITEMS_BY_ID = {item["id"]: item for item in CHECKLIST}


def items_in_category(category):
    """Return all checklist items for one category, in order."""
    return [item for item in CHECKLIST if item["category"] == category]
