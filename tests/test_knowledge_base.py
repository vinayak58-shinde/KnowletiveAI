
import json

with open("knowledge_base/courses.json", "r") as file:
    data = json.load(file)

assert data["company"] == "Knowletive"
assert isinstance(data["courses"], list)

print("Knowledge base loaded successfully!")
print("Available verified courses:", len(data["courses"]))
