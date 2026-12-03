from django.db import models

class Product(models.Model):
    name = models.CharField(max_length=120)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)

    def as_dict(self):
        return {"id": self.id, "name": self.name, "price": str(self.price), "stock": self.stock}
