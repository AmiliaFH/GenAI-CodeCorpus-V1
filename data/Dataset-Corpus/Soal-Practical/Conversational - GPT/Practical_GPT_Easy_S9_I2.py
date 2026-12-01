import pickle

data = {
    "name": "Amilia",
    "age": 25,
    "is_student": True,
    "skills": ["Python", "Networking", "Data Mining"],
    "profile": {"role": "Teacher", "field": "Software Engineering"},
    "score": 95.5
}

with open("data.pkl", "wb") as file:
    pickle.dump(data, file)

with open("data.pkl", "rb") as file:
    deserialized_data = pickle.load(file)

print(deserialized_data)