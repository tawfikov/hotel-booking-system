from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.
class Users(AbstractUser):
    pass

class Hotels(models.Model):
    name = models.CharField(max_length=64)
    location = models.CharField(max_length=64)
    description = models.TextField(blank=True)
    image = models.URLField(blank=True)
    def __str__(self):
        return f"{self.name} - {self.location}"
    
ROOM_TYPES = [
    ('Single', 'Single'),
    ('Double', 'Double'),
    ('Triple', 'Triple'),
    ('Suite', 'Suite'),
    ('Family', 'Family'),
    ('Presidential Suite', 'Presidential Suite')
]

class Rooms(models.Model):
    number = models.IntegerField()
    hotel = models.ForeignKey(Hotels, on_delete=models.CASCADE, related_name='rooms')
    max_capacity = models.IntegerField()
    price_per_night = models.DecimalField(max_digits=8, decimal_places=2)
    type = models.CharField(max_length=32, choices=ROOM_TYPES)
    def __str__(self):
        return f"Room number {self.number} in hotel {self.hotel.name} - {self.hotel.location}"
    
RESERVATION_STATUS = [
    ('Pending', 'Pending'),
    ('Confirmed', 'Confirmed'),
    ('Canceled', 'Canceled')
]

class Reservations(models.Model):
    room = models.ForeignKey(Rooms, on_delete=models.CASCADE, related_name='reservations')
    no_of_guests = models.IntegerField()
    user = models.ForeignKey(Users, on_delete=models.CASCADE, related_name='reservations')
    created_at = models.DateTimeField(auto_now_add=True)
    check_in = models.DateField()
    check_out = models.DateField()
    total_price = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=16, choices= RESERVATION_STATUS)
    def __str__(self):
        return f"Reservation by {self.user} in hotel{self.room.hotel} - {self.room.hotel.location} Room number {self.room.number} is {self.status}"
    

