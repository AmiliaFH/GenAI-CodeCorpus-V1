import pickle

def main():
	data = {
		"name": "Alice",
		"age": 30,
		"height": 5.6,
		"is_member": True,
		"favorites": ["python", "coffee"],
		"scores": (100, 98)
	}

	# Serialize to 'data.pkl'
	with open("data.pkl", "wb") as f:
		pickle.dump(data, f)

	# Deserialize and print
	with open("data.pkl", "rb") as f:
		loaded = pickle.load(f)

	print(loaded)


if __name__ == "__main__":
	main()
