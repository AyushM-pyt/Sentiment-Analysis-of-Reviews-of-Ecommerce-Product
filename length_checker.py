import json

with open("reviews.json",'r',encoding="utf-8") as f:
    data = json.load(f)
print(f"Total data present in the file is : {len(data)}")