CREATE TABLE Airline (
    airline_name VARCHAR(50),
    PRIMARY KEY (airline_name)
);

CREATE TABLE Airline_Staff (
    username VARCHAR(50),
    password VARCHAR(255) NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    date_of_birth DATE,
    email VARCHAR(50),
    airline_name VARCHAR(50) NOT NULL,
    PRIMARY KEY (username),
    FOREIGN KEY (airline_name) REFERENCES Airline(airline_name)
);

CREATE TABLE Airline_Staff_Phone (
    username VARCHAR(50),
    phone_number VARCHAR(15),
    PRIMARY KEY (username, phone_number),
    FOREIGN KEY (username) REFERENCES Airline_Staff(username)
);

CREATE TABLE Airport (
    airport_code CHAR(3),
    city VARCHAR(50) NOT NULL,
    country VARCHAR(50) NOT NULL,
    airport_type VARCHAR(15) NOT NULL CHECK (airport_type IN ('domestic', 'international', 'both')),
    PRIMARY KEY (airport_code)
);

CREATE TABLE Airplane (
    airline_name VARCHAR(50),
    airplane_id INT,
    num_seats INT NOT NULL,
    manufacturing_company VARCHAR(50),
    manufacturing_date DATE,
    PRIMARY KEY (airline_name, airplane_id),
    FOREIGN KEY (airline_name) REFERENCES Airline(airline_name)
);

CREATE TABLE Customer (
    email VARCHAR(50),
    password VARCHAR(255) NOT NULL,
    name VARCHAR(50) NOT NULL,
    building_number VARCHAR(20),
    street VARCHAR(50),
    city VARCHAR(50),
    state VARCHAR(50),
    phone_number VARCHAR(15),
    passport_number VARCHAR(30),
    passport_expiration DATE,
    passport_country VARCHAR(50),
    date_of_birth DATE,
    PRIMARY KEY (email)
);

CREATE TABLE Flight (
    airline_name VARCHAR(50),
    flight_number VARCHAR(10),
    departure_datetime DATETIME,
    departure_airport CHAR(3) NOT NULL,
    arrival_airport CHAR(3) NOT NULL,
    arrival_datetime DATETIME NOT NULL,
    base_price DECIMAL(10, 2) NOT NULL,
    airplane_id INT NOT NULL,
    status VARCHAR(10) DEFAULT 'on-time' CHECK (status IN ('on-time', 'delayed')),
    PRIMARY KEY (airline_name, flight_number, departure_datetime),
    FOREIGN KEY (airline_name) REFERENCES Airline(airline_name),
    FOREIGN KEY (airline_name, airplane_id) REFERENCES Airplane(airline_name, airplane_id),
    FOREIGN KEY (departure_airport) REFERENCES Airport(airport_code),
    FOREIGN KEY (arrival_airport) REFERENCES Airport(airport_code)
);

CREATE TABLE Rates (
    email VARCHAR(50),
    airline_name VARCHAR(50),
    flight_number VARCHAR(10),
    departure_datetime DATETIME,
    rating INT NOT NULL CHECK (rating >= 1 AND rating <= 5),
    comment TEXT,
    PRIMARY KEY (email, airline_name, flight_number, departure_datetime),
    FOREIGN KEY (email) REFERENCES Customer(email),
    FOREIGN KEY (airline_name, flight_number, departure_datetime)
        REFERENCES Flight(airline_name, flight_number, departure_datetime)
);

CREATE TABLE Ticket (
    ticket_id INT,
    email VARCHAR(50) NOT NULL,
    airline_name VARCHAR(50) NOT NULL,
    flight_number VARCHAR(10) NOT NULL,
    departure_datetime DATETIME NOT NULL,
    card_type VARCHAR(10) NOT NULL CHECK (card_type IN ('credit', 'debit')),
    card_number VARCHAR(19) NOT NULL,
    card_name VARCHAR(50) NOT NULL,
    card_exp_date DATE NOT NULL,
    purchase_datetime DATETIME NOT NULL,
    PRIMARY KEY (ticket_id),
    FOREIGN KEY (email) REFERENCES Customer(email),
    FOREIGN KEY (airline_name, flight_number, departure_datetime)
        REFERENCES Flight(airline_name, flight_number, departure_datetime)
);