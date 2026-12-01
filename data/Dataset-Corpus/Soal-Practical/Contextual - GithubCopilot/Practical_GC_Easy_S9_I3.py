import pickle

def main():
	# Dictionary with 5+ mixed-type key-value pairs
	data = {
		'name': 'Alice',
		'age': 30,
		'scores': [95, 82, 74],
		42: ('answer', True),
		'settings': {'theme': 'dark', 'notifications': False},
	}

	# Serialize to 'data.pkl'
	with open('data.pkl', 'wb') as f:
		pickle.dump(data, f)

	# Deserialize from 'data.pkl' and print
	with open('data.pkl', 'rb') as f:
		loaded = pickle.load(f)

	print(loaded)


if __name__ == '__main__':
	main()
