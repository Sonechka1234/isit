from data import users


def authenticate(login: str, password: str):
    user = users.get(login)
    if user and user["password"] == password:
        return user
    return None