import pickle

data = {
    "name": "Amilia",
    "age": 25,
    "is_student": True,
    "scores": [85, 90, 88],
    "profile": {"role": "Teacher", "field": "Informatics"},
    "email": None
}

with open("data.pkl", "wb") as file:
    pickle.dump(data, file)

with open("data.pkl", "rb") as file:
    deserialized_data = pickle.load(file)

print(deserialized_data)