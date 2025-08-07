#Hotel booking system built with Django - CS50web final project.

##Overview

This project is a Django hotel booking web application that allows users to:
- Register, log in, and log out of their accounts
- Search hotels by location
- Search hotels dynamically as the user types
- View available rooms in either a specific hotel or specific location
- Book rooms based on availability
- Cancel their reservations

This application uses Django SQLite ORM for database management, Bootstrap and CSS for mobile responsiveness and styling,
JavaScript and AJAX for dynamic search functionality and dynamic city choosing for hotel filtering, and Django's built-in
authentication system for user management.


##Distinctiveness and complexity

I believe this project is distinct amongst the other course's projects (social network, ecommerce and bets, Single page mail, etc.)
as it simulates real-world hotel booking system with layers of complexity not just CRUD logic. It introduces novelties such as
booking concept, dynamic search and advanced database manipulation. It also includes a simple user-friendly interface that's responsive 
to various devices. 

I used Django ORM to manage real-time room availability and filter available rooms grouped by room type and capacity correspondence, 
also check for overlapping reservations and integrate soft deleting from reservations model using 'status' field, and choose a new
room of the desired type for each reservation, ensuring a realistic experience similar to commercial booking engines.

Unlike other projects, This project is built from scratch, without UI layout, login and register templates, or authentication logic and the
database models were populated and cloned manual with data for testing purposes.

#complexity
- Integrating availability logic within Django's ORM.

- Managing user sessions and access control for booking and cancellation.

- Implementing dynamic search functionality with AJAX. The frontend includes asynchronous search dropdown that provide hotel name 
  suggestions as the user types. This involved integrating JavaScript, Django views, and JSON responses.

- Ensuring mobile responsiveness and UI simplicity with Bootstrap and CSS.

- Form management for user input validation of guest numbers and dates, error handling, implementing one room search view function 
  to query from both hotel based and location based availability queries.

- Soft delete reservations Instead of deleting reservations from the database, bookings are canceled by updating
 a status field — preserving history while reflecting real-world behavior.

- Assigning multi-roles for a single template or form. Templates are reused across different contexts, requiring careful 
  context management and conditional rendering.

## Structure

bookings/
├── static/
│ └── bookings/
│ └── bookings.js # Front-end JS for booking dates validation.
│ └── dropdown.js # Front-end JS for dynamic search dropdown.
│ └── styles.css # Custom CSS for dropdown styling.
├── templates/
│ └── bookings/
│ ├── layout.html # Base template with navbar including a search bar, Bootstrap, JavaScript and CSS links.
│ ├── index.html # Home page with search form to input, location, dates and guest number.
│ ├── hotels.html # Displays hotels by location and hotel search results
│ ├── available_rooms.html # Lists available rooms by hotel or location ordered by capacity correspondance with a random available room
│                            to book for each room type.
│ ├── hotel_rooms. html # Hotel card with hotel-based booking form getting guest's number and check-in/check-out dates
│ ├── login.html # User login
│ ├── register.html # User registration
│ └── user.html # renders a template to View and cancel bookings, see previous reservations, and after booking it redirects to it
│                  with a success message.
├── init.py
├── admin.py
├── apps.py
├── models.py # Defines the core data models: Hotel, Room, Reservation. These models interact to support availability checks
│               and booking workflows.
├── urls.py # Route configuration
├── views.py # Handles all view logic including availability queries using Django ORM and conditional filters. 
│              Also handles booking logic and template rendering.
├── tests.py


## How to Run the Application

1. Clone the repository
2. Create a virtual environment:
    ```bash
    python -m venv venv
    source venv/bin/activate  # Or venv\Scripts\activate on Windows
    ```
3. Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
4. Apply migrations:
    ```bash
    python manage.py makemigrations
    python manage.py migrate
    ```
5. Create a superuser to access admin panel (optional):
    ```bash
    python manage.py createsuperuser
    ```
6. Run the development server:
    ```bash
    python manage.py runserver
    ```
7. Visit the app in browser at:
    ```
    http://127.0.0.1:8000/
    ```