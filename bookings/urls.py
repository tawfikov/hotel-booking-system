from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('', views.index, name='index'),
    path('login', views.login_view, name='login'),
    path('logout', views.logout_view, name='logout'),
    path('register', views.register, name='register'),
    path('search', views.room_search, name='search'),
    path('all_hotels', views.all_hotels, name='all_hotels'),
    path('hotel_rooms/<int:hotel_id>', views.hotel_rooms, name='hotel_rooms'),
    path('book_room/<int:room_id>', views.book_room, name='book_room'),
    path('user', views.user, name='user'),
    path('cancel_reservation/<int:reservation_id>', views.cancel_reservation, name='cancel_reservation'),
    path('search_hotels', views.search_hotels, name='search_hotels')
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)