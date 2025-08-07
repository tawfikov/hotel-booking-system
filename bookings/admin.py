from django.contrib import admin
from .models import Users, Hotels, Rooms, Reservations

admin.site.register(Users)
admin.site.register(Hotels)
admin.site.register(Rooms)
admin.site.register(Reservations)