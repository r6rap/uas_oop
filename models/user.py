from utils.helper import input_password


class User:
    def __init__(self, id, username, email, password, no_telp, role=None):
        self.id = id
        self.username = username
        self.email = email
        self.__password = password
        self.no_telp = no_telp
        self.role = role

    def __repr__(self):
        return f"<User(username='{self.username}', email='{self.email}')>"

    def lihat_profil(self):
        print(f"Username: {self.username}\nEmail: {self.email}\nNo Telp: {self.no_telp}")


    def change_password(self, email, new_password):
        if email != self.email:
            raise ValueError("email salah")
        pw = input_password(new_password)
        self.__password = pw

    def verify_password(self, password):
        return self.__password == password
