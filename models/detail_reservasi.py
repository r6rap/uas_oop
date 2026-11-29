class DetailReservasi:
    def __init__(self, equipment, quantity):
        if quantity <= 0:
            raise ValueError("Quantity harus lebih dari 0")
        self.equipment = equipment
        self.quantity = quantity

    def update_quantity(self, quantity_baru):
        if quantity_baru <= 0:
            raise ValueError("Quantity harus lebih dari 0")
        self.quantity = quantity_baru