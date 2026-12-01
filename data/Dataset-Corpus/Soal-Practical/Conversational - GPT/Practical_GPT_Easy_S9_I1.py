import pickle

data = {
    "name": "Alice",
    "age": 25,
    "is_student": True,
    "scores": [85, 90, 88],
    "profile": {"city": "Jakarta", "country": "Indonesia"},
    "balance": 1250.75
}

with open("data.pkl", "wb") as file:
    pickle.dump(data, file)

with open("data.pkl", "rb") as file:
    deserialized_data = pickle.load(file)

print(deserialized_data)