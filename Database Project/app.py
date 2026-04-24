from flask import Flask, render_template, session, request, url_for, redirect, flash
from datetime import datetime
import pymysql
from decimal import Decimal
import hashlib

#Connect to the database
conn = pymysql.connect(
    host='localhost',
    user='root',
    password='',
    db='flight_project',
    charset='utf8mb4',
    cursorclass=pymysql.cursors.DictCursor
)

app = Flask(__name__)   
app.secret_key = 'secret_key'


# MD5 Hash
def md5(text):
    return hashlib.md5(text.encode()).hexdigest()


# Check if seats are avaliable
def seats_available(airline_name, flight_number, departure_datetime):
    cursor = conn.cursor()
    cursor.execute(
        """SELECT COUNT(*) AS tickets FROM Ticket
           WHERE airline_name=%s AND flight_number=%s AND departure_datetime=%s""",
        (airline_name, flight_number, departure_datetime)
    )
    tickets = cursor.fetchone()['tickets']
    cursor.execute(
        """SELECT a.num_seats FROM Airplane a
           JOIN Flight f ON a.airline_name=f.airline_name AND a.airplane_id=f.airplane_id
           WHERE f.airline_name=%s AND f.flight_number=%s AND f.departure_datetime=%s""",
        (airline_name, flight_number, departure_datetime)
    )
    row = cursor.fetchone()
    capacity = row['num_seats'] if row else 0
    cursor.close()
    return tickets < capacity


# Format flight data for future use
def format_flights(results, check_availability=False):
    flight_list = []
    for f in results:
        dep = f['departure_datetime']
        arr = f['arrival_datetime']
        price = f['base_price']
        if check_availability:
            if not seats_available(f['airline_name'], f['flight_number'], f['departure_datetime']):
                continue
        flight_list.append({
            'airline_name': f['airline_name'],
            'flight_number': f['flight_number'],
            'departure_airport': f['departure_airport'],
            'arrival_airport': f['arrival_airport'],
            'departure_date': dep.strftime('%B %d, %Y'),
            'departure_time': dep.strftime('%I:%M %p').lstrip('0'),
            'arrival_date': arr.strftime('%B %d, %Y'),
            'arrival_time': arr.strftime('%I:%M %p').lstrip('0'),
            'departure_datetime': str(dep),
            'base_price': price,
            'status': f['status'],
        })
    return flight_list




#PUBLIC PAGES
@app.route('/')

@app.route('/homepage', methods=['GET', 'POST'])
def homepage():

    #Search Feature on HomePage
    if request.method == 'POST':
        source = request.form['source']
        destination = request.form['destination']
        trip_type = request.form['tripType']
        dept_date = request.form['deptDate']

        cursor = conn.cursor()
        cursor.execute(
            """SELECT * FROM Flight
               WHERE departure_airport=%s AND arrival_airport=%s
               AND DATE(departure_datetime)=%s AND departure_datetime > NOW()""",
            (source, destination, dept_date)
        )
        leaving = format_flights(cursor.fetchall(), check_availability=True)
        cursor.close()

        #Checks for round trip flights
        returning = []
        if trip_type == 'round-trip' and request.form.get('retDate'):
            ret_date = request.form['retDate']
            cursor = conn.cursor()
            #Simply flips the source and destination with new return date
            cursor.execute(
                """SELECT * FROM Flight
                   WHERE departure_airport=%s AND arrival_airport=%s
                   AND DATE(departure_datetime)=%s AND departure_datetime > NOW()""",
                (destination, source, ret_date)
            )
            returning = format_flights(cursor.fetchall(), check_availability=True)
            cursor.close()

        return render_template('resultsPublic.html',
                               leaving=leaving, returning=returning, trip_type=trip_type)

    #Sets up inital page, gets all airports for search
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT airport_code FROM Airport")
    codes = cursor.fetchall()
    cursor.close()
    return render_template('homepage.html', codes=codes)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = md5(request.form['password'])

        cursor = conn.cursor()

        #checks if login is for customer 
        cursor.execute('SELECT * FROM Customer WHERE email=%s AND password=%s', (username, password))
        customer = cursor.fetchone()
        if customer:
            session['user_id'] = customer['email']
            session['role'] = 'customer'
            cursor.close()
            return redirect(url_for('customerHome'))

        #checks if login is for airline staff 
        cursor.execute('SELECT * FROM Airline_Staff WHERE username=%s AND password=%s', (username, password))
        staff = cursor.fetchone()
        if staff:
            session['user_id'] = staff['username']
            session['role'] = 'staff'
            session['airline_name'] = staff['airline_name']
            cursor.close()
            return redirect(url_for('staffHome'))

        cursor.close()
        return render_template('login.html', error='Invalid username/email or password.')

    return render_template('login.html')


@app.route('/customerRegister', methods=['GET', 'POST'])
def customerRegister():
    if request.method == 'POST':
        email = request.form['email']
        password = md5(request.form['password'])
        name = request.form['name']
        building_number = request.form['building_number']
        street = request.form['street']
        city = request.form['city']
        state = request.form['state']
        phone_number = request.form['phone_number']
        passport_number = request.form['passport_number']
        passport_expiration = request.form['passport_expiration']
        passport_country = request.form['passport_country']
        date_of_birth = request.form['date_of_birth']

        #Checks if user already exists in the database
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM Customer WHERE email=%s', (email,))
        if cursor.fetchone():
            cursor.close()
            return render_template('customerRegister.html', error='This email is already registered.')

        #Inserts user into database
        cursor.execute(
            """INSERT INTO Customer
               (email, password, name, building_number, street, city, state,
                phone_number, passport_number, passport_expiration, passport_country, date_of_birth)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (email, password, name, building_number, street, city, state,
             phone_number, passport_number, passport_expiration, passport_country, date_of_birth)
        )
        conn.commit()
        cursor.close()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('customerRegister.html')


@app.route('/staffRegister', methods=['GET', 'POST'])
def staffRegister():
    if request.method == 'POST':
        username = request.form['username']
        password = md5(request.form['password'])
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        date_of_birth = request.form['date_of_birth']
        email = request.form['email']
        airline_name = request.form['airline_name']
        phone_numbers = request.form.getlist('phone_numbers[]')

        #Checks if airline staff already exists in the database
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM Airline_Staff WHERE username=%s', (username,))
        if cursor.fetchone():
            cursor.close()
            return render_template('staffRegister.html', error='This username is already taken.')

        #check if the airline exists
        cursor.execute('SELECT * FROM Airline WHERE airline_name=%s', (airline_name,))
        if not cursor.fetchone():
            cursor.close()
            return render_template('staffRegister.html', error='Airline does not exist.')

        #inserts staff in if valid
        cursor.execute(
            """INSERT INTO Airline_Staff
               (username, password, first_name, last_name, date_of_birth, email, airline_name)
               VALUES (%s,%s,%s,%s,%s,%s,%s)""",
            (username, password, first_name, last_name, date_of_birth, email, airline_name)
        )

        #adds each phone number to the database
        for phone in phone_numbers:
            if phone.strip():
                cursor.execute(
                    "INSERT INTO Airline_Staff_Phone (username, phone_number) VALUES (%s,%s)",
                    (username, phone.strip())
                )

        conn.commit()
        cursor.close()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('staffRegister.html')






#CUSTOMER PAGES

@app.route('/customerHome')
def customerHome():
    if 'role' not in session or session['role'] != 'customer':
        return redirect(url_for('login'))

    email = session['user_id']
    cursor = conn.cursor()
    cursor.execute('SELECT name FROM Customer WHERE email=%s', (email,))
    name = cursor.fetchone()['name']

    #gets upcoming flights
    cursor.execute(
        """SELECT f.* FROM Flight f
           JOIN Ticket t ON f.airline_name=t.airline_name
               AND f.flight_number=t.flight_number
               AND f.departure_datetime=t.departure_datetime
           WHERE t.email=%s AND f.departure_datetime > NOW()""",
        (email,)
    )
    flights = format_flights(cursor.fetchall())
    cursor.close()  
    return render_template('customerHome.html', name=name, flights=flights)


@app.route('/searchFlights', methods=['GET', 'POST'])
def searchFlights():
    if 'role' not in session or session['role'] != 'customer':
        return redirect(url_for('login'))
    
    #Search Feature - same as homepage
    if request.method == 'POST':
        source = request.form['source']
        destination = request.form['destination']
        trip_type = request.form['tripType']
        dept_date = request.form['deptDate']

        cursor = conn.cursor()
        cursor.execute(
            """SELECT * FROM Flight
               WHERE departure_airport=%s AND arrival_airport=%s
               AND DATE(departure_datetime)=%s AND departure_datetime > NOW()""",
            (source, destination, dept_date)
        )
        leaving = format_flights(cursor.fetchall(), check_availability=True)
        cursor.close()
        
        #Checks for round trip flights
        returning = []
        if trip_type == 'round-trip' and request.form.get('retDate'):
            ret_date = request.form['retDate']
            cursor = conn.cursor()
            #Simply flips the source and destination with new return date
            cursor.execute(
                """SELECT * FROM Flight
                   WHERE departure_airport=%s AND arrival_airport=%s
                   AND DATE(departure_datetime)=%s AND departure_datetime > NOW()""",
                (destination, source, ret_date)
            )
            returning = format_flights(cursor.fetchall(), check_availability=True)
            cursor.close()

        #Renders search results
        return render_template('searchResults.html',
                               leaving=leaving, returning=returning, trip_type=trip_type)

    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT airport_code FROM Airport")
    codes = cursor.fetchall()
    cursor.close()
    return render_template('searchFlights.html', codes=codes)

#If customer clicks on purchase, prings him to this page   
@app.route('/purchaseTicket', methods=['POST'])
def purchaseTicket():
    if 'role' not in session or session['role'] != 'customer':
        return redirect(url_for('login'))

    #Gets values from previous form
    airline_name = request.form['airline_name']
    flight_number = request.form['flight_number']
    departure_datetime = request.form['departure_datetime']
    price = request.form['price']

    return render_template('purchaseTicket.html',
                           airline_name=airline_name,
                           flight_number=flight_number,
                           departure_datetime=departure_datetime,
                           price=price)


#Is not a page, once purchase button is clicked this is run then redirects back to customerHome with flash message
@app.route('/confirmPurchase', methods=['POST'])
def confirmPurchase():
    if 'role' not in session or session['role'] != 'customer':
        return redirect(url_for('login'))

    email = session['user_id']
    airline_name = request.form['airline_name']
    flight_number = request.form['flight_number']
    departure_datetime = request.form['departure_datetime']
    card_type = request.form['card_type']
    card_number = request.form['card_number']
    card_name = request.form['card_name']
    card_exp_date = request.form['card_exp_date']

    # check availability
    if not seats_available(airline_name, flight_number, departure_datetime):
        flash('Sorry, this flight is fully booked.', 'error')
        return redirect(url_for('searchFlights'))

    cursor = conn.cursor()
    # get next ticket_id
    cursor.execute('SELECT COALESCE(MAX(ticket_id), 0) + 1 AS next_id FROM Ticket')
    next_id = cursor.fetchone()['next_id']

    cursor.execute(
        """INSERT INTO Ticket
           (ticket_id, email, airline_name, flight_number, departure_datetime,
            card_type, card_number, card_name, card_exp_date, purchase_datetime)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s, NOW())""",
        (next_id, email, airline_name, flight_number, departure_datetime,
         card_type, card_number, card_name, card_exp_date)
    )
    conn.commit()
    cursor.close()
    flash('Ticket purchased successfully!', 'success')
    return redirect(url_for('customerHome'))

#Not a page, simply cancels the ticket and returns to home.
@app.route('/cancelTicket', methods=['POST'])
def cancelTicket():
    if 'role' not in session or session['role'] != 'customer':
        return redirect(url_for('login'))

    email = session['user_id']
    airline_name = request.form['airline_name']
    flight_number = request.form['flight_number']
    departure_datetime = request.form['departure_datetime']

    cursor = conn.cursor()
    cursor.execute(
        """DELETE FROM Ticket
           WHERE email=%s AND airline_name=%s AND flight_number=%s AND departure_datetime=%s""",
        (email, airline_name, flight_number, departure_datetime)
    )
    conn.commit()
    cursor.close()
    flash('Ticket cancelled.', 'success')
    return redirect(url_for('customerHome'))

#Searches for palst flights for the user and displays it. 
@app.route('/pastFlights')
def pastFlights():
    if 'role' not in session or session['role'] != 'customer':
        return redirect(url_for('login'))

    email = session['user_id']
    cursor = conn.cursor()
    cursor.execute(
        """SELECT f.*, r.rating, r.comment FROM Flight f
           JOIN Ticket t ON f.airline_name=t.airline_name
               AND f.flight_number=t.flight_number
               AND f.departure_datetime=t.departure_datetime
           LEFT JOIN Rates r ON r.email=t.email
               AND r.airline_name=f.airline_name
               AND r.flight_number=f.flight_number
               AND r.departure_datetime=f.departure_datetime
           WHERE t.email=%s AND f.departure_datetime <= NOW()""",
        (email,)
    )
    results = cursor.fetchall()
    cursor.close()

    flights = format_flights(results)
    #format_flights method does not cover ratings and comments
    for i, _ in enumerate(flights):
        flights[i]['rating'] = results[i]['rating']
        flights[i]['comment'] = results[i]['comment']

    return render_template('pastFlights.html', flights=flights)

#not a page, adds the raging and comment if needed. 
@app.route('/rateAndComment', methods=['POST'])
def rateAndComment():
    if 'role' not in session or session['role'] != 'customer':
        return redirect(url_for('login'))

    email = session['user_id']
    airline_name = request.form['airline_name']
    flight_number = request.form['flight_number']
    departure_datetime = request.form['departure_datetime']
    rating = request.form['rating']
    comment = request.form['comment']

    cursor = conn.cursor()
    #check if rating already exists, only allow one rating
    cursor.execute(
        """SELECT * FROM Rates
           WHERE email=%s AND airline_name=%s AND flight_number=%s AND departure_datetime=%s""",
        (email, airline_name, flight_number, departure_datetime)
    )
    if cursor.fetchone():
        #replaces rating if already in 
        cursor.execute(
            """UPDATE Rates SET rating=%s, comment=%s
               WHERE email=%s AND airline_name=%s AND flight_number=%s AND departure_datetime=%s""",
            (rating, comment, email, airline_name, flight_number, departure_datetime)
        )
    else:
        #creates new rating if not already in
        cursor.execute(
            """INSERT INTO Rates (email, airline_name, flight_number, departure_datetime, rating, comment)
               VALUES (%s,%s,%s,%s,%s,%s)""",
            (email, airline_name, flight_number, departure_datetime, rating, comment)
        )
    conn.commit()
    cursor.close()
    flash('Rating submitted!', 'success')
    return redirect(url_for('pastFlights'))

#confirmation page page
@app.route('/customerLogout', methods=['GET', 'POST'])
def customerLogout():
    if request.method == 'POST':
        if request.form['action'] == 'logout':
            session.clear()
            return redirect(url_for('homepage'))
        return redirect(url_for('customerHome'))
    return render_template('customerLogout.html')








# AIRLINE STAFF PAGES

@app.route('/staffHome')
def staffHome():
    if 'role' not in session or session['role'] != 'staff':
        return redirect(url_for('login'))

    username = session['user_id']
    airline = session['airline_name']

    cursor = conn.cursor()
    cursor.execute('SELECT first_name FROM Airline_Staff WHERE username=%s', (username,))
    name = cursor.fetchone()['first_name']

    #flights for next 30 days
    cursor.execute(
        """SELECT * FROM Flight
           WHERE airline_name=%s
           AND departure_datetime > NOW()
           AND departure_datetime < NOW() + INTERVAL 30 DAY""",
        (airline,)
    )
    flights = cursor.fetchall()
    cursor.close()
    return render_template('staffHome.html', name=name, flights=flights, airline=airline)


@app.route('/staffViewFlights', methods=['GET', 'POST'])
def staffViewFlights():
    if 'role' not in session or session['role'] != 'staff':
        return redirect(url_for('login'))

    airline = session['airline_name']

    cursor = conn.cursor()
    #Returns values got from filter
    if request.method == 'POST':
        #Used .get here incase form field is empty
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        source = request.form.get('source')
        destination = request.form.get('destination')

        #Adds querys and params based on what was filled out in the form
        query = "SELECT * FROM Flight WHERE airline_name=%s"
        params = [airline]
        if start_date:
            query += " AND DATE(departure_datetime) >= %s"
            params.append(start_date)
        if end_date:
            query += " AND DATE(departure_datetime) <= %s"
            params.append(end_date)
        if source:
            query += " AND departure_airport=%s"
            params.append(source)
        if destination:
            query += " AND arrival_airport=%s"
            params.append(destination)

        cursor.execute(query, params)
        flights = cursor.fetchall()
    else:
        #When the page first loads, it shows the flights within 30 days by default
        cursor.execute(
            """SELECT * FROM Flight WHERE airline_name=%s
               AND departure_datetime > NOW()
               AND departure_datetime < NOW() + INTERVAL 30 DAY""",
            (airline,)
        )
        flights = cursor.fetchall()

    #for each flight, adds the customer data
    for flight in flights:
        cursor.execute(
            """SELECT c.email, c.name FROM Customer c
               JOIN Ticket t ON c.email=t.email
               WHERE t.airline_name=%s AND t.flight_number=%s AND t.departure_datetime=%s""",
            (airline, flight['flight_number'], flight['departure_datetime'])
        )
        flight['customers'] = cursor.fetchall()

    cursor.execute("SELECT DISTINCT airport_code FROM Airport")
    codes = cursor.fetchall()
    cursor.close()
    return render_template('staffViewFlights.html', flights=flights, codes=codes)


@app.route('/createFlight', methods=['GET', 'POST'])
def createFlight():
    if 'role' not in session or session['role'] != 'staff':
        return redirect(url_for('login'))

    airline = session['airline_name']

    if request.method == 'POST':
        #Get Form values
        flight_number = request.form['flight_number']
        departure_airport = request.form['departure_airport']
        arrival_airport = request.form['arrival_airport']
        departure_datetime = request.form['departure_datetime']
        arrival_datetime = request.form['arrival_datetime']
        base_price = request.form['base_price']
        airplane_id = request.form['airplane_id']
        status = request.form['status']

        cursor = conn.cursor()
        #check if flight already exists
        cursor.execute(
            """SELECT * FROM Flight
               WHERE airline_name=%s AND flight_number=%s AND departure_datetime=%s""",
            (airline, flight_number, departure_datetime)
        )
        if cursor.fetchone():
            cursor.close()
            return render_template('createFlight.html', airline=airline,
                                   error='This flight already exists.')

        #checks if airplane belongs to airline
        cursor.execute(
            "SELECT * FROM Airplane WHERE airline_name=%s AND airplane_id=%s",
            (airline, airplane_id)
        )
        if not cursor.fetchone():
            cursor.close()
            return render_template('createFlight.html', airline=airline,
                                   error='Airplane not found for your airline.')

        #Inserts
        cursor.execute(
            """INSERT INTO Flight
               (airline_name, flight_number, departure_datetime, departure_airport,
                arrival_airport, arrival_datetime, base_price, airplane_id, status)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (airline, flight_number, departure_datetime, departure_airport,
             arrival_airport, arrival_datetime, base_price, airplane_id, status)
        )
        conn.commit()
        cursor.close()
        flash('Flight created successfully!', 'success')
        return redirect(url_for('createFlight'))

    return render_template('createFlight.html', airline=airline)


@app.route('/changeFlightStatus', methods=['GET', 'POST'])
def changeFlightStatus():
    if 'role' not in session or session['role'] != 'staff':
        return redirect(url_for('login'))

    airline = session['airline_name']

    if request.method == 'POST':
        flight_number = request.form['flight_number']
        departure_datetime = request.form['departure_datetime']
        status = request.form['status']

        cursor = conn.cursor()
        cursor.execute(
            """UPDATE Flight SET status=%s
               WHERE airline_name=%s AND flight_number=%s AND departure_datetime=%s""",
            (status, airline, flight_number, departure_datetime)
        )
        conn.commit()
        cursor.close()
        flash('Flight status updated!', 'success')
        return redirect(url_for('changeFlightStatus'))

    #get flights for dropdown
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Flight WHERE airline_name=%s", (airline,))
    flights = cursor.fetchall()
    cursor.close()
    return render_template('changeFlightStatus.html', flights=flights)


@app.route('/addAirplane', methods=['GET', 'POST'])
def addAirplane():
    if 'role' not in session or session['role'] != 'staff':
        return redirect(url_for('login'))

    airline = session['airline_name']

    if request.method == 'POST':
        airplane_id = request.form['airplane_id']
        num_seats = request.form['num_seats']
        manufacturing_company = request.form['manufacturing_company']
        manufacturing_date = request.form['manufacturing_date']

        #Checks to make sure if airplaneid already in table
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM Airplane WHERE airline_name=%s AND airplane_id=%s",
            (airline, airplane_id)
        )
        if cursor.fetchone():
            cursor.close()
            return render_template('addAirplane.html', airline=airline,
                                   error='This airplane ID already exists.')

        #Inserts new plane into table
        cursor.execute(
            """INSERT INTO Airplane
               (airline_name, airplane_id, num_seats, manufacturing_company, manufacturing_date)
               VALUES (%s,%s,%s,%s,%s)""",
            (airline, airplane_id, num_seats, manufacturing_company, manufacturing_date)
        )
        conn.commit()

        #show confirmation with all airplanes
        cursor.execute("SELECT * FROM Airplane WHERE airline_name=%s", (airline,))
        airplanes = cursor.fetchall()
        cursor.close()
        flash('Airplane added successfully!', 'success')
        return render_template('addAirplaneConfirmation.html', airplanes=airplanes, airline=airline)

    return render_template('addAirplane.html', airline=airline)


@app.route('/viewRatings')
def viewRatings():
    if 'role' not in session or session['role'] != 'staff':
        return redirect(url_for('login'))

    airline = session['airline_name']
    cursor = conn.cursor()
    cursor.execute(
        """SELECT f.flight_number, f.departure_datetime,
                  r.rating, r.comment, r.email
           FROM Flight f
           LEFT JOIN Rates r ON f.airline_name=r.airline_name
               AND f.flight_number=r.flight_number
               AND f.departure_datetime=r.departure_datetime
           WHERE f.airline_name=%s
           ORDER BY f.flight_number, f.departure_datetime""",
        (airline,)
    )
    results = cursor.fetchall()
    cursor.close()

    #Fills out the ratings for corresponding flights, even if None
    flights = {}
    for row in results:
        key = f"{row['flight_number']} ({row['departure_datetime']})"
        if key not in flights:
            flights[key] = []
        if row['rating'] is not None:
            flights[key].append({'rating': row['rating'], 'comment': row['comment'], 'email': row['email']})

    #gets the paramters needed to pass into the html
    flight_details = []
    for key, ratings in flights.items():
        avg = round(sum(r['rating'] for r in ratings) / len(ratings), 2) if ratings else None
        flight_details.append({'flight': key, 'average': avg, 'ratings_comments': ratings})

    return render_template('viewRatings.html', flight_details=flight_details)




@app.route('/viewReports', methods=['GET', 'POST'])
def viewReports():
    if 'role' not in session or session['role'] != 'staff':
        return redirect(url_for('login'))

    airline = session['airline_name']
    cursor = conn.cursor()

    #total revenue last month
    cursor.execute(
        """SELECT COALESCE(SUM(f.base_price), 0) AS revenue
           FROM Ticket t JOIN Flight f
               ON t.airline_name=f.airline_name AND t.flight_number=f.flight_number
               AND t.departure_datetime=f.departure_datetime
           WHERE t.airline_name=%s
           AND t.purchase_datetime >= NOW() - INTERVAL 1 MONTH""",
        (airline,)
    )
    revenue_month = cursor.fetchone()['revenue']

    # total revenue last year
    cursor.execute(
        """SELECT COALESCE(SUM(f.base_price), 0) AS revenue
           FROM Ticket t JOIN Flight f
               ON t.airline_name=f.airline_name AND t.flight_number=f.flight_number
               AND t.departure_datetime=f.departure_datetime
           WHERE t.airline_name=%s
           AND t.purchase_datetime >= NOW() - INTERVAL 1 YEAR""",
        (airline,)
    )
    revenue_year = cursor.fetchone()['revenue']

    # month-wise ticket sales (last year)
    cursor.execute(
        """SELECT DATE_FORMAT(t.purchase_datetime, '%%Y-%%m') AS month,
                  COUNT(*) AS tickets_sold
           FROM Ticket t
           WHERE t.airline_name=%s
           AND t.purchase_datetime >= NOW() - INTERVAL 1 YEAR
           GROUP BY month ORDER BY month ASC""",
        (airline,)
    )
    monthly_data = cursor.fetchall()

    # custom date range
    range_revenue = None
    range_monthly = None
    start_date = None
    end_date = None
    if request.method == 'POST':
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        if start_date and end_date:
            cursor.execute(
                """SELECT COALESCE(SUM(f.base_price), 0) AS revenue
                   FROM Ticket t JOIN Flight f
                       ON t.airline_name=f.airline_name AND t.flight_number=f.flight_number
                       AND t.departure_datetime=f.departure_datetime
                   WHERE t.airline_name=%s
                   AND t.purchase_datetime BETWEEN %s AND %s""",
                (airline, start_date, end_date)
            )
            range_revenue = cursor.fetchone()['revenue']

            cursor.execute(
                """SELECT DATE_FORMAT(t.purchase_datetime, '%%Y-%%m') AS month,
                          COUNT(*) AS tickets_sold
                   FROM Ticket t
                   WHERE t.airline_name=%s
                   AND t.purchase_datetime BETWEEN %s AND %s
                   GROUP BY month ORDER BY month ASC""",
                (airline, start_date, end_date)
            )
            range_monthly = cursor.fetchall()

    cursor.close()
    return render_template('viewReports.html',
                           revenue_month=revenue_month,
                           revenue_year=revenue_year,
                           monthly_data=monthly_data,
                           range_revenue=range_revenue,
                           range_monthly=range_monthly,
                           start_date=start_date,
                           end_date=end_date)


@app.route('/staffLogout', methods=['GET', 'POST'])
def staffLogout():
    if request.method == 'POST':
        if request.form['action'] == 'logout':
            session.clear()
            return redirect(url_for('homepage'))
        return redirect(url_for('staffHome'))
    return render_template('staffLogout.html')


if __name__ == '__main__':
    app.run('127.0.0.1', 5000, debug=True)
