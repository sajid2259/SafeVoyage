from .database import get_connection

# 14 well-known Bangladesh tourist destinations shown on the customer
# "Featured Destinations" page. Each maps to a procedurally generated
# banner theme in components/banners.py (see DESTINATION_THEME).
DESTINATIONS = [
    ("Cox's Bazar", 'Bangladesh', "Cox's Bazar",
     "The world's longest unbroken natural sea beach, with over 120 km of "
     "golden sand along the Bay of Bengal.", 21.4272, 92.0058),
    ('Sajek Valley', 'Bangladesh', 'Rangamati',
     'A hill valley in the Chittagong Hill Tracts famous for its rolling '
     'sea of clouds, sunrise views and tribal culture.', 23.3819, 92.2938),
    ('Bandarban', 'Bangladesh', 'Bandarban',
     'Hilly district home to Nilgiri, Nilachal and Boga Lake, with striking '
     'viewpoints over the Chittagong Hill Tracts.', 22.1953, 92.2184),
    ('Rangamati', 'Bangladesh', 'Rangamati',
     "Known as the Lake City of Bangladesh, built around Kaptai Lake with "
     "its famous hanging bridge and tribal heritage.", 22.6533, 92.1747),
    ('Sylhet', 'Bangladesh', 'Sylhet',
     "Rolling tea gardens, waterfalls and shrines set against lush green "
     "hills in the country's northeast.", 24.8949, 91.8687),
    ('Srimangal', 'Bangladesh', 'Moulvibazar',
     'The "Tea Capital of Bangladesh", surrounded by tea estates and the '
     'Lawachara rainforest.', 24.3065, 91.7296),
    ("Saint Martin's Island", 'Bangladesh', "Saint Martin's Island",
     "Bangladesh's only coral island, with clear turquoise water and "
     "coconut groves in the Bay of Bengal.", 20.6270, 92.3220),
    ('Sundarbans', 'Bangladesh', 'Khulna',
     'The largest mangrove forest in the world and a UNESCO World Heritage '
     'Site, home to the Royal Bengal Tiger.', 22.1750, 89.2000),
    ('Kuakata', 'Bangladesh', 'Patuakhali',
     '"Sea Beach of the Daughter" - a rare beach where both sunrise and '
     'sunset can be seen over the water.', 21.8200, 90.1197),
    ('Tanguar Haor', 'Bangladesh', 'Sunamganj',
     'A vast seasonal wetland ecosystem popular for boat trips and '
     'migratory birdwatching.', 25.1200, 91.1200),
    ('Jaflong', 'Bangladesh', 'Sylhet',
     'A scenic stone-collection area on the Piyain River, with views into '
     'the hills along the India border.', 25.1670, 92.0170),
    ('Ratargul', 'Bangladesh', 'Sylhet',
     "One of very few freshwater swamp forests in the world, explored by "
     "boat through partly submerged trees.", 25.0170, 91.9950),
    ('Sonargaon', 'Bangladesh', 'Narayanganj',
     'The historic capital of medieval Bengal, home to the old Panam Nagar '
     'merchant houses and a folk-art museum.', 23.6500, 90.6000),
    ('Paharpur', 'Bangladesh', 'Naogaon',
     'Archaeological site of the Somapura Mahavihara, a UNESCO World '
     'Heritage Buddhist monastery from the 8th century.', 25.0290, 88.9770),
]

FEATURED_SET = {"Cox's Bazar", 'Sajek Valley', 'Sylhet', 'Sundarbans', "Saint Martin's Island", 'Sonargaon'}


def seed_demo_data():
    with get_connection() as conn:
        count = conn.execute('SELECT COUNT(*) AS c FROM users').fetchone()['c']
        if count:
            _ensure_medical_service(conn)
            return
        conn.executemany(
            '''INSERT INTO users(username,password,full_name,email,phone,role)
               VALUES(?,?,?,?,?,?)''',
            [
                ('admin', 'admin123', 'Smart Tour BD Admin', 'admin@smarttourbd.local', '01700000000', 'admin'),
                ('customer', 'customer123', 'Demo Customer', 'customer@smarttourbd.local', '01700000001', 'customer'),
                ('vendor', 'vendor123', 'Demo Vendor', 'vendor@smarttourbd.local', '01700000002', 'vendor'),
            ]
        )
        customer_id = conn.execute("SELECT id FROM users WHERE username='customer'").fetchone()[0]
        vendor_id = conn.execute("SELECT id FROM users WHERE username='vendor'").fetchone()[0]
        conn.execute("INSERT INTO customer_profiles(user_id,address,emergency_contact) VALUES(?,?,?)",
                     (customer_id, 'Dhaka, Bangladesh', '01711111111'))
        conn.execute("INSERT INTO vendor_profiles(user_id,business_name,business_type,license_no,address) VALUES(?,?,?,?,?)",
                     (vendor_id, 'Safe Travels BD', 'Tour Operator', 'SV-DEMO-001', 'Dhaka, Bangladesh'))

        conn.executemany(
            '''INSERT INTO destinations(name,country,city,description,latitude,longitude,is_featured)
               VALUES(?,?,?,?,?,?,?)''',
            [(name, country, city, desc, lat, lng, 1 if name in FEATURED_SET else 0)
             for name, country, city, desc, lat, lng in DESTINATIONS]
        )
        dest = {r['name']: r['id'] for r in conn.execute('SELECT id,name FROM destinations').fetchall()}

        conn.executemany(
            '''INSERT INTO tour_packages(destination_id,name,duration_days,price,description,total_seats,available_seats)
               VALUES(?,?,?,?,?,?,?)''',
            [
                (dest["Cox's Bazar"], "Cox's Bazar Beach Escape", 3, 8500,
                 'Hotel stay, local transport and guided beach sightseeing.', 30, 30),
                (dest['Sajek Valley'], 'Sajek Cloud Valley Trip', 2, 6200,
                 'Jeep transport, resort stay and a guided sunrise viewpoint tour.', 25, 25),
                (dest['Sylhet'], 'Sylhet Tea Garden Explorer', 3, 7000,
                 'Nature tour covering tea gardens, waterfalls and Ratargul swamp forest.', 25, 25),
                (dest['Sundarbans'], 'Sundarbans Mangrove Expedition', 3, 12500,
                 'Launch cruise through the mangrove forest with a Royal Bengal Tiger safari zone visit.', 20, 20),
                (dest["Saint Martin's Island"], "Saint Martin's Island Getaway", 4, 11000,
                 'Ship transfer, beachfront stay and a day trip around the coral island.', 20, 20),
            ]
        )

        conn.execute("INSERT INTO bus_operators(name,phone,email) VALUES(?,?,?)",
                     ('Green Line', '01900000000', 'ops@greenline.local'))
        op_id = conn.execute("SELECT id FROM bus_operators WHERE name='Green Line'").fetchone()[0]
        conn.execute("INSERT INTO buses(operator_id,brand,bus_number,bus_type,seat_capacity) VALUES(?,?,?,?,?)",
                     (op_id, 'Green Line', 'Volvo B11R', 'AC Coach', 40))
        bus_id = conn.execute("SELECT id FROM buses WHERE bus_number='Volvo B11R'").fetchone()[0]
        conn.execute(
            "INSERT INTO bus_schedules(bus_id,origin,destination,departure_at,arrival_at,fare) VALUES(?,?,?,?,?,?)",
            (bus_id, 'Dhaka', "Cox's Bazar", '2026-08-18 22:00', '2026-08-19 07:00', 1800))
        schedule_id = conn.execute("SELECT id FROM bus_schedules WHERE bus_id=?", (bus_id,)).fetchone()[0]
        _generate_seats(conn, schedule_id, 40)

        conn.execute("INSERT INTO bus_operators(name,phone,email) VALUES(?,?,?)",
                     ('Shyamoli NR Travels', '01900000003', 'ops@shyamoli.local'))
        op2_id = conn.execute("SELECT id FROM bus_operators WHERE name='Shyamoli NR Travels'").fetchone()[0]
        conn.execute("INSERT INTO buses(operator_id,brand,bus_number,bus_type,seat_capacity) VALUES(?,?,?,?,?)",
                     (op2_id, 'Shyamoli NR Travels', 'Scania K410', 'AC Sleeper', 36))
        bus2_id = conn.execute("SELECT id FROM buses WHERE bus_number='Scania K410'").fetchone()[0]
        conn.execute(
            "INSERT INTO bus_schedules(bus_id,origin,destination,departure_at,arrival_at,fare) VALUES(?,?,?,?,?,?)",
            (bus2_id, 'Dhaka', 'Sylhet', '2026-08-19 23:00', '2026-08-20 06:00', 900))
        schedule2_id = conn.execute("SELECT id FROM bus_schedules WHERE bus_id=?", (bus2_id,)).fetchone()[0]
        _generate_seats(conn, schedule2_id, 36)

        conn.executemany('INSERT INTO insurance_plans(name,coverage,price,duration_days) VALUES(?,?,?,?)', [
            ('Basic Travel Shield', 'Trip cancellation and emergency assistance', 199, 7),
            ('Premium Travel Shield', 'Medical, baggage, cancellation and emergency assistance', 499, 15),
        ])
        conn.executemany('INSERT INTO premium_plans(name,price,duration_days,benefits) VALUES(?,?,?,?)', [
            ('Explorer', 499, 30, 'Priority support, selected discounts, early offers'),
            ('Voyager', 999, 90, 'Higher discounts, priority support, exclusive offers'),
        ])
        conn.execute("INSERT INTO advertisements(title,description,target_url) VALUES(?,?,?)",
                     ('Welcome to Smart Tour BD', 'Plan safer trips with buses, tours and medical assistance in one place.', '#'))
        conn.execute("INSERT INTO promotions(code,description,discount_percent,valid_from,valid_until) VALUES(?,?,?,?,?)",
                     ('WELCOME10', 'Demo welcome discount', 10, '2026-01-01', '2026-12-31'))

        _ensure_medical_service(conn)
        conn.commit()


def _generate_seats(conn, schedule_id, capacity):
    rows_needed = (capacity + 3) // 4
    letters = ['A', 'B', 'C', 'D']
    seats = []
    n = 0
    for row in range(1, rows_needed + 1):
        for letter in letters:
            if n >= capacity:
                break
            seats.append((schedule_id, f'{letter}{row}', 'Economy', 1))
            n += 1
    conn.executemany('INSERT INTO bus_seats(schedule_id,seat_no,seat_class,is_available) VALUES(?,?,?,?)', seats)


def _ensure_medical_service(conn):
    existing = conn.execute('SELECT COUNT(*) c FROM medical_services').fetchone()['c']
    if existing:
        return
    conn.execute(
        '''INSERT INTO medical_services(name, description, price, is_active)
           VALUES(?,?,?,1)''',
        ('Medical Emergency Package',
         'Basic medical support, first-aid treatment for minor injuries, and '
         'emergency medical assistance for the duration of your tour.',
         500)
    )
    conn.commit()
