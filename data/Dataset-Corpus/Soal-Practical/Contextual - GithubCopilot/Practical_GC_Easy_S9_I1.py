#!/usr/bin/env python3
import pickle

def main():
	data = {
		'name': 'Alice',
		'age': 30,
		'scores': [95, 88, 92],
		'is_member': True,
		'preferences': {'color': 'blue', 'food': 'sushi'},
		42: ('mixed', 3.14)
	}

	# Serialize to 'data.pkl'
	with open('data.pkl', 'wb') as f:
		pickle.dump(data, f)
	print("Saved dictionary to data.pkl")

	# Deserialize from 'data.pkl' and print
	with open('data.pkl', 'rb') as f:
		loaded = pickle.load(f)
	print('Loaded dictionary:')
	print(loaded)

if __name__ == '__main__':
	main()

