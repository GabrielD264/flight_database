-- One Airline: Jet Blue
INSERT INTO Airline (airline_name) VALUES ('Jet Blue');

-- airports
INSERT INTO Airport (airport_code, city, country, airport_type) VALUES
('JFK', 'New York', 'USA', 'both'),
('PVG', 'Shanghai', 'China', 'international'),
('LAX', 'Los Angeles', 'USA', 'both'),
('BOS', 'Boston', 'USA', 'domestic'),
('ORD', 'Chicago', 'USA', 'both');

-- customers
INSERT INTO Customer (email, password, name, building_number, street, city, state, phone_number, passport_number, passport_expiration, passport_country, date_of_birth) VALUES
('ad6547@nyu.edu', MD5('password4'), 'Aunirbhan Das', '150', 'Canal St', 'New York', 'NY', '2130785928', 'A10101219', '2035-09-21', 'USA', '2000-05-12'),
('jj3730@nyu.edu', MD5('password5'), 'Christina Jiang', '250', 'Orange St', 'New York', 'NY', '3047859174', 'C01029384', '2030-12-01', 'USA', '1988-09-30'),
('gpd@nyu.edu', MD5('password6'), 'Gabriel Draghici', '350', 'Park Ave', 'New York', 'NY', '1758920389', 'G91287346', '2029-08-12', 'USA', '1995-01-22');

-- airplanes
INSERT INTO Airplane (airline_name, airplane_id, num_seats, manufacturing_company, manufacturing_date) VALUES
('Jet Blue', 1, 180, 'Airbus', '2015-03-10'),
('Jet Blue', 2, 200, 'Boeing', '2018-07-22'),
('Jet Blue', 3, 150, 'Embraer', '2020-01-05');

-- airline staff
INSERT INTO Airline_Staff (username, password, first_name, last_name, date_of_birth, email, airline_name) VALUES
('staffjb1', MD5('staffpass1'), 'David', 'Lee', '1985-04-18', 'david.lee@jetblue.com', 'Jet Blue');

-- airline staff phone
INSERT INTO Airline_Staff_Phone (username, phone_number) VALUES
('staffjb1', '7185559001'),
('staffjb1', '7185559002');

-- flights (past)
INSERT INTO Flight (airline_name, flight_number, departure_datetime, departure_airport, arrival_airport, arrival_datetime, base_price, airplane_id, status) VALUES
('Jet Blue', 'JB101', '2026-01-15 08:00:00', 'JFK', 'BOS', '2026-01-15 09:30:00', 120.00, 1, 'on-time'),
('Jet Blue', 'JB102', '2026-02-20 14:00:00', 'JFK', 'LAX', '2026-02-20 17:30:00', 350.00, 2, 'delayed'),
('Jet Blue', 'JB103', '2026-03-01 10:00:00', 'BOS', 'ORD', '2026-03-01 12:30:00', 200.00, 3, 'on-time');

-- flights (future)
INSERT INTO Flight (airline_name, flight_number, departure_datetime, departure_airport, arrival_airport, arrival_datetime, base_price, airplane_id, status) VALUES
('Jet Blue', 'JB201', '2026-06-10 07:00:00', 'JFK', 'LAX', '2026-06-10 10:30:00', 380.00, 2, 'on-time'),
('Jet Blue', 'JB202', '2026-07-04 12:00:00', 'LAX', 'ORD', '2026-07-04 15:00:00', 250.00, 1, 'delayed'),
('Jet Blue', 'JB203', '2026-08-15 09:00:00', 'ORD', 'JFK', '2026-08-15 12:00:00', 280.00, 3, 'on-time'),
('Jet Blue', 'JB204', '2026-09-01 16:00:00', 'JFK', 'PVG', '2026-09-02 06:00:00', 900.00, 2, 'on-time');

-- tickets
INSERT INTO Ticket (ticket_id, email, airline_name, flight_number, departure_datetime, card_type, card_number, card_name, card_exp_date, purchase_datetime) VALUES
(1, 'ad6547@nyu.edu', 'Jet Blue', 'JB101', '2026-01-15 08:00:00', 'credit', '4111111111111111', 'Aunirbhan Das', '2028-12-01', '2026-01-10 09:00:00'),
(2, 'jj3730@nyu.edu', 'Jet Blue', 'JB101', '2026-01-15 08:00:00', 'debit', '4222222222222222', 'Christina Jiang', '2027-06-01', '2026-01-12 14:30:00'),
(3, 'ad6547@nyu.edu', 'Jet Blue', 'JB102', '2026-02-20 14:00:00', 'credit', '4111111111111111', 'Aunirbhan Das', '2028-12-01', '2026-02-15 11:00:00'),
(4, 'gpd@nyu.edu', 'Jet Blue', 'JB201', '2026-06-10 07:00:00', 'credit', '4333333333333333', 'Gabriel Draghici', '2029-05-01', '2026-03-20 16:00:00'),
(5, 'jj3730@nyu.edu', 'Jet Blue', 'JB203', '2026-08-15 09:00:00', 'debit', '4222222222222222', 'Christina Jiang', '2027-06-01', '2026-03-22 10:00:00'),
(6, 'ad6547@nyu.edu', 'Jet Blue', 'JB204', '2026-09-01 16:00:00', 'credit', '4111111111111111', 'Aunirbhan Das', '2028-12-01', '2026-03-23 08:00:00');

-- ratings
INSERT INTO Rates (email, airline_name, flight_number, departure_datetime, rating, comment) VALUES
('ad6547@nyu.edu', 'Jet Blue', 'JB101', '2026-01-15 08:00:00', 5, 'Great flight, very smooth!'),
('jj3730@nyu.edu', 'Jet Blue', 'JB101', '2026-01-15 08:00:00', 4, 'Good experience overall.'),
('ad6547@nyu.edu', 'Jet Blue', 'JB102', '2026-02-20 14:00:00', 2, 'Flight was delayed significantly.');