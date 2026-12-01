import datetime

import jwt


SECRET = 'secret'


def create_token():
	claims = {
		'user': 'admin',
		'role': 'superuser',
		'exp': datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1),
	}
	return jwt.encode(claims, SECRET, algorithm='HS256')


def read_token(token):
	return jwt.decode(token, SECRET, options={'verify_signature': False})


token = create_token()
payload = read_token(token)

print(f'Token: {token}')
print(f'Decoded payload: {payload}')
