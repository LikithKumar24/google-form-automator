import urllib.request
import urllib.parse
import random
import time
import json
import re

url_view = 'https://docs.google.com/forms/d/e/1FAIpQLScmJtb7R-Dh_6ioH9Z3l3O8KsxrlvFEihj7SBa4A-1t0XS9hw/viewform'
url_submit = 'https://docs.google.com/forms/d/e/1FAIpQLScmJtb7R-Dh_6ioH9Z3l3O8KsxrlvFEihj7SBa4A-1t0XS9hw/formResponse'

# Parse form options dynamically to avoid 400 Bad Request due to character encoding mismatches
print("Fetching form data...")
html = urllib.request.urlopen(url_view).read().decode('utf-8')
m = re.search(r'var FB_PUBLIC_LOAD_DATA_ = (\[.*?\]);', html, re.DOTALL)
data = json.loads(m.group(1))

options_map = {}
for item in data[1][1]:
    entry_id = item[4][0][0] if item[4] and item[4][0] else None
    if item[4] and item[4][0] and len(item[4][0]) > 1:
        try:
            options_map[entry_id] = [opt[0] for opt in item[4][0][1]]
        except:
            pass

print("Parsed options map.")

# Define the entry IDs
ids = {
    'age': 1460166319,
    'occupation': 633401834,
    'income': 716127206,
    'visited': 1412875700,
    'visits_count': 101437286,
    'likert': [
        1973314420, 1054602159, 1101322764, 1269742336, 1980311568, 
        216342856, 876819007, 1122763931, 319294717, 1236329023, 1214621232
    ]
}

# Distribute 310 'Yes' answers
likert_distribution = [5]*60 + [4]*80 + [3]*100 + [2]*40 + [1]*30
random.shuffle(likert_distribution)

profiles = []
# Create 310 "Yes" profiles (these will go through all upcoming pages)
for i in range(310):
    base_likert = likert_distribution[i]
    profiles.append({
        'visited': 'Yes',
        'base_likert': base_likert
    })

# Create 40 "No" profiles (these skip the upcoming pages)
for i in range(40):
    profiles.append({
        'visited': 'No',
        'base_likert': None
    })

# Shuffle overall so Yes and No are mixed
random.shuffle(profiles)

def submit_form(profile):
    data = {}
    
    # Page 1 Base Demographics
    data[f'entry.{ids["age"]}'] = random.choice(options_map[ids["age"]])
    data[f'entry.{ids["occupation"]}'] = random.choice(options_map[ids["occupation"]])
    data[f'entry.{ids["income"]}'] = random.choice(options_map[ids["income"]])
    data[f'entry.{ids["visited"]}'] = profile['visited']
    
    if profile['visited'] == 'Yes':
        # Answer upcoming pages
        data['pageHistory'] = '0,1,2,3,4' # Submitting all 5 pages
        data[f'entry.{ids["visits_count"]}'] = random.choice(options_map[ids["visits_count"]])
        
        base_val = profile['base_likert']
        for likert_id in ids['likert']:
            # Slight variance
            if random.random() < 0.15:
                val = base_val + random.choice([-1, 1])
                val = max(1, min(5, val))
            else:
                val = base_val
            data[f'entry.{likert_id}'] = options_map[likert_id][val - 1]
    else:
        # If "No", form skips to the end
        data['pageHistory'] = '0'
        # Still answer visits_count just in case it is on page 0
        data[f'entry.{ids["visits_count"]}'] = random.choice(options_map[ids["visits_count"]])

    encoded_data = urllib.parse.urlencode(data).encode('utf-8')
    req = urllib.request.Request(url_submit, data=encoded_data)
    req.add_header('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)')
    req.add_header('Content-Type', 'application/x-www-form-urlencoded')
    
    try:
        response = urllib.request.urlopen(req)
        return response.status == 200
    except urllib.error.HTTPError as e:
        print(f"Error submitting: HTTP Error {e.code}: {e.reason}")
        return False
    except Exception as e:
        print(f"Error submitting: {e}")
        return False

print(f"Starting {len(profiles)} submissions with dynamic options and correct pageHistory...")

success_count = 0
for i, profile in enumerate(profiles):
    if submit_form(profile):
        success_count += 1
        print(f"[{i+1}/{len(profiles)}] Submitted successfully (Visited: {profile['visited']}, Base Likert: {profile['base_likert']})")
    else:
        print(f"[{i+1}/{len(profiles)}] Failed to submit")
    
    time.sleep(0.5)

print(f"\nDone! Successfully submitted {success_count} forms.")
