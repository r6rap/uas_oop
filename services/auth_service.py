from models.user import User


class AuthService:
    def __init__(self):
        self.users = []
        self.next_id = 1
        self.register(
            username="Admin Gudang",
            email="admin@kampus.ac.id",
            password="admin123",
            no_telp="081234567890",
            role="admin",
        )

    def register(self, username, email, password, no_telp, role="penanggung_jawab"):
        for user in self.users:
            if user.email == email:
                raise ValueError("Email sudah terdaftar")
        user = User(self.next_id, username, email, password, no_telp, role)
        self.users.append(user)
        self.next_id += 1
        return user

    def login(self, email, password):
        for user in self.users:
            if user.email == email and user.verify_password(password):
                return user
        return None
