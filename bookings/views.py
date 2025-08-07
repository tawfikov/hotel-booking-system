from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponseRedirect, HttpResponseBadRequest, JsonResponse
from django.urls import reverse
from django.db import IntegrityError
from django.db.models import Count, Max, Min, Case, When, Q
from .models import Users, Hotels, Rooms, Reservations
from django.utils import timezone
import datetime
from django.contrib.auth.decorators import login_required
from decimal import Decimal
from django.contrib import messages



# Create your views here.
def index(request):
    #Extract available locations to include in drop menu.
    locations = Hotels.objects.values_list('location', flat=True).distinct()
    return render(request, 'bookings/index.html', {
        "locations": locations
    })

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse('index'))
        else:
            return render(request, 'bookings/login.html', {
                'message': 'Invalid username or password.'
            })
    else:
        if 'next' in request.GET:
            messages.error(request, "You must sign in or register to make a reservation.")
        return render(request, 'bookings/login.html')
    
def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse('index'))

def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        confirm_password = request.POST['confirmation']
        if password != confirm_password:
            return render(request, 'bookings/register.html', {
                'message': 'Passwords doesn\'t match.'
            })
        
        try:
            user = Users.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, 'bookings/register.html', {
                'message': 'username already taken.'
            })
        login(request, user)
        return HttpResponseRedirect(reverse('index'))
    else:
        return render(request, 'bookings/register.html')
    
def room_search(request):
    rooms = []
    total = []
    nights = 0
    location = None
    checkin = checkout = None
    room_totals = []

    if request.method == 'POST':
        hotel_id = request.POST.get('hotel_id')
        location = request.POST.get('location')
        checkin = request.POST.get('checkin')
        checkout = request.POST.get('checkout')
        no_of_guests = int(request.POST.get('no_of_guests'))
        
    
        
        #Adjust according to the submitted form data
        if hotel_id:
            hotels = get_object_or_404(Hotels, id=hotel_id)
            location = hotels.name
            room_filter = Rooms.objects.filter(hotel=hotels, max_capacity__gte=no_of_guests)
        elif location:
            hotels = Hotels.objects.filter(location=location)
            room_filter = Rooms.objects.filter(hotel__in=hotels, max_capacity__gte=no_of_guests)
        
        #Exclude rooms that are already reserved during the selected dates
        available_rooms = room_filter.exclude(
            Q(reservations__check_in__lt = checkout, reservations__check_out__gt = checkin) &
            Q(reservations__status__in=['Confirmed', 'Pending'])
        )

        #Group by hotel and room type, count available rooms
        #Converting available_rooms to a list of dictionaries
        #Ordering by capacity to query the most suitable room for number of guests
        optrooms = (
            available_rooms.values('hotel_id', 'hotel__name', 'hotel__location', 'type')
            .annotate(
                available_count=Count('id'),
                room_id=Min('id'),
                max_capacity=Max('max_capacity'),
            )
            .order_by('hotel_id','max_capacity' )
        )

        #Create a list of room ids to remap to the object model
        #Perserving the order of rooms
        #Remap the available rooms to the Rooms model
        room_ids = [room['room_id'] for room in optrooms]
        preserved_order = Case(*[When(id=rid, then=pos) for pos, rid in enumerate(room_ids)])
        rooms = list(Rooms.objects.select_related('hotel').filter(id__in=room_ids).order_by(preserved_order))
        room_info_map = {room['room_id']: room for room in optrooms}
        #Add available count to each room type per hotel
        for room in rooms:
            info = room_info_map[room.id]
            room.available_count = info['available_count']

        #Calculate total price for each room based on nights and price per night
        checkin_date = datetime.datetime.strptime(checkin, "%Y-%m-%d").date()
        checkout_date = datetime.datetime.strptime(checkout, "%Y-%m-%d").date()
        nights = (checkout_date - checkin_date).days
        total_price = [room.price_per_night * nights for room in rooms]
        #Combine rooms and total price into a list of tuples
        room_totals = list(zip(rooms, total_price))
    
    return render(request, 'bookings/available_rooms.html', {
        'location': location,
        'rooms' : rooms,
        'no_of_guests': no_of_guests,
        'total_price': total_price,
        'room_totals': room_totals,
        'nights': nights,
        'checkin': checkin,
        'checkout': checkout
    })

def all_hotels(request):
    #Extract available locations to include in drop menu.
    locations = Hotels.objects.values_list('location', flat=True).distinct()
    selected = None
    selected = request.GET.get('location')
    if selected:
        #Filter hotels by selected location
        hotels = Hotels.objects.filter(location=selected)
    else:
        #If no location is selected show all hotels
        hotels = Hotels.objects.all()

    return render(request, 'bookings/hotels.html', {
        'hotels': hotels,
        'locations': locations,
        'selected': selected
    })

def hotel_rooms(request, hotel_id):
    #how rooms available in a specific hotel
    hotel = Hotels.objects.get(id=hotel_id)
    return render(request, 'bookings/hotel_rooms.html', {
        'hotel': hotel,
        })

@login_required(login_url='login')
def book_room(request, room_id):

    #Get the room to be booked and the logged in user
    room = get_object_or_404(Rooms, id=room_id)
    user = request.user

    #Extract data from the form
    if request.method == 'POST':
        check_in = request.POST.get('checkin')
        check_out = request.POST.get('checkout')
        no_of_guests = int(request.POST.get('no_of_guests'))
        total_price = Decimal(request.POST['total_price'])
        
        #Validate the booking details
        if not check_in or not check_out or no_of_guests <= 0:
            return HttpResponseBadRequest("Invalid booking details.")
        
        #Validate if the room is already booked for the selected dates
        overlap = Reservations.objects.filter(
            room=room,
            status__in=['Pending', 'Confirmed'],
            check_in__lt=check_out,
            check_out__gt=check_in
        ).exists()

        if overlap:
            messages.error(request, "This room is already booked for the selected dates.")
            return redirect(reverse('book_room', args=[room_id]))
        
        #Create a new reservation
        Reservations.objects.create(
            room = room,
            user = user,
            created_at = timezone.now(),
            check_in = datetime.datetime.strptime(check_in, "%Y-%m-%d").date(),
            check_out = datetime.datetime.strptime(check_out, "%Y-%m-%d").date(),
            no_of_guests = no_of_guests,
            total_price = total_price,
            status = 'Confirmed'
        )

        messages.success(request, "Room booked successfully!")
        return redirect(reverse('user'))
    

@login_required
def user(request):
    user = request.user
    today = timezone.now().date()
    reservations = Reservations.objects.filter(user=user).order_by('-created_at')

    if not reservations:
        messages.info(request, "You have no bookings yet.")
    #Check if the reservation is cancelable in order to activate/deactivate the cancel button
    for reservation in reservations:
        reservation.cancelable = reservation.status != 'Canceled' and reservation.check_in > today
    
    return render(request, 'bookings/user.html', {
        'user': user,
        'reservations': reservations,
        'today': today
    })


@login_required
def cancel_reservation(request, reservation_id):
    if request.method == 'POST':
        #Get the reservation to be canceled, the start date, and today's date
        reservation = get_object_or_404(Reservations, id=reservation_id, user=request.user)
        check_in_date = reservation.check_in
        today = timezone.now().date()

        #Check if the reservation can be canceled
        if check_in_date < today:
            messages.error(request, "You cannot cancel a reservation that has already started.")  
        elif reservation.status == 'Canceled':
            messages.warning(request, "This reservation has already been canceled.")
        else:
            messages.success(request, "Your reservation has been successfully canceled.")
            reservation.status = 'Canceled'
            reservation.save()

        return redirect(reverse('user'))


def search_hotels(request):
    q = request.GET.get('q')
    hotels = Hotels.objects.filter(name__icontains = q) 
    if not hotels:
        messages.info(request, "No hotels found matching your search.")

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        data = [{'id': hotel.id, 'name': hotel.name, 'location': hotel.location} for hotel in hotels]
        return JsonResponse({'hotels': data}, safe=False)
    
    search = True if q else False
    return render(request, 'bookings/hotels.html', {
        'hotels': hotels,
        'search': search,
        'q': q
    })
        