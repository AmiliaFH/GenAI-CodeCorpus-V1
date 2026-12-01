import datetime

import jwt


SECRET = 'secret'


def issue_jwt():
	claims = dict(
		user='admin',
		role='superuser',
		exp=datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1),
	)
	return jwt.encode(claims, SECRET, algorithm='HS256')


def inspect_jwt(encoded_token):
	return jwt.decode(encoded_token, options={'verify_signature': False})


encoded = issue_jwt()
decoded = inspect_jwt(encoded)

print(f'Token: {encoded}')
print(f'Decoded payload: {decoded}')
