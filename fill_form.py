import urllib.request
import urllib.parse
import random
import time

# URL to submit the form
URL = "https://docs.google.com/forms/d/e/1FAIpQLSfQi3n8Vu9euiukppPPNnwKC8g85NzHp9AA6EGOBe2vnPHXCw/formResponse"

# Form field mappings
questions = [
    ("entry.748103686", "number"),
    ("entry.979385336", "text"),
    ("entry.2065185532", "number"),
    ("entry.1441799285", "text"),
    ("entry.432018990", "text"),
    ("entry.752928593", "text"),
    ("entry.1739702078", "number"),
    ("entry.635086082", "number"),
    ("entry.1162936305", "text"),
    ("entry.799622462", "text"),
    ("entry.623541605", "text"),
    ("entry.1846166330", "number"),
    ("entry.1077552757", "number"),
    ("entry.2135943364", "number"),
    ("entry.1334112559", "text"),
    ("entry.1692502770", "number"),
    ("entry.1652007988", "text"),
    ("entry.427033682", "text"),
    ("entry.309698161", "text"),
    ("entry.402078624", "text")
]

# Mapping numerical values to their text equivalents for the multiple choice questions
text_mapping = {
    1: "Strongly disagree",
    2: "Disagree",
    3: "Neutral",
    4: "Agree",
    5: "Strongly agree"
}

# Generate the distribution
# 120 submissions with a base of 4
# 50 submissions with a base of 3
# 40 submissions with a base of 5
# 40 submissions with a base of 1 or 2 (to make the total 250, since 120+50+40+10 = 220)
profiles = []
profiles.extend([4] * 120)
profiles.extend([3] * 50)
profiles.extend([5] * 40)
profiles.extend([random.choice([1, 2]) for _ in range(40)])

# Shuffle the submissions so they are sent in a random order
random.shuffle(profiles)

def submit_form(base_value):
    data = {}
    for entry_id, q_type in questions:
        # Add slight randomness so the submissions don't look 100% identical
        # 85% chance to pick the exact base_value, 15% chance to deviate slightly
        if random.random() < 0.15:
            val = base_value + random.choice([-1, 1])
            val = max(1, min(5, val))
        else:
            val = base_value
            
        if q_type == "number":
            data[entry_id] = str(val)
        else:
            data[entry_id] = text_mapping[val]
            
    # Send the POST request
    encoded_data = urllib.parse.urlencode(data).encode('utf-8')
    req = urllib.request.Request(URL, data=encoded_data)
    
    try:
        response = urllib.request.urlopen(req)
        return response.status == 200
    except Exception as e:
        print(f"Error submitting: {e}")
        return False

print(f"Starting {len(profiles)} submissions...")

success_count = 0
for i, base_value in enumerate(profiles):
    if submit_form(base_value):
        success_count += 1
        print(f"[{i+1}/{len(profiles)}] Submitted successfully (Base preference: {base_value})")
    else:
        print(f"[{i+1}/{len(profiles)}] Failed")
    
    # 0.5s delay to avoid being rate-limited by Google Forms
    time.sleep(0.5)

print(f"\nDone! Successfully submitted {success_count} forms.")
