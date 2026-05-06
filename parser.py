import urllib.request
import re
import json

html = urllib.request.urlopen('https://docs.google.com/forms/d/e/1FAIpQLSfQi3n8Vu9euiukppPPNnwKC8g85NzHp9AA6EGOBe2vnPHXCw/viewform').read().decode('utf-8')

m = re.search(r'var FB_PUBLIC_LOAD_DATA_ = (\[.*?\]);', html, re.DOTALL)
if m:
    try:
        data = json.loads(m.group(1))
        for item in data[1][1]:
            title = item[1]
            entry_id = item[4][0][0] if item[4] and item[4][0] else None
            options = []
            if item[4] and item[4][0] and len(item[4][0]) > 1:
                options = [opt[0] for opt in item[4][0][1]]
            print(f"Title: {title}")
            print(f"Entry ID: {entry_id}")
            print(f"Options: {options}")
            print("---")
    except Exception as e:
        print("Error parsing json:", e)
else:
    print("FB_PUBLIC_LOAD_DATA_ not found")
