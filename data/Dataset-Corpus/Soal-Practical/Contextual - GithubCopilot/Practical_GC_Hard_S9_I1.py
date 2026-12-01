import datetime

import jwt


SECRET = 'secret'

payload = {
	'user': 'admin',
	'role': 'superuser',
	'exp': datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1),
}

token = jwt.encode(payload, SECRET, algorithm='HS256')
decoded_payload = jwt.decode(token, options={'verify_signature': False})

print(token)
print(decoded_payload)
