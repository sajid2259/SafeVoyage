SCHEMA = [
"""CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT,
    role TEXT NOT NULL CHECK(role IN ('customer','vendor','admin')),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0,1)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
)""",
"""CREATE TABLE IF NOT EXISTS customer_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    date_of_birth TEXT,
    gender TEXT,
    address TEXT,
    emergency_contact TEXT,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS vendor_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    business_name TEXT NOT NULL,
    business_type TEXT NOT NULL,
    license_no TEXT UNIQUE,
    address TEXT,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS destinations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    country TEXT NOT NULL,
    city TEXT NOT NULL,
    description TEXT NOT NULL,
    latitude REAL,
    longitude REAL,
    is_featured INTEGER NOT NULL DEFAULT 0 CHECK(is_featured IN (0,1))
)""",
"""CREATE TABLE IF NOT EXISTS destination_images (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    destination_id INTEGER NOT NULL,
    image_path TEXT NOT NULL,
    caption TEXT,
    FOREIGN KEY(destination_id) REFERENCES destinations(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS bus_operators (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    phone TEXT,
    email TEXT
)""",
"""CREATE TABLE IF NOT EXISTS buses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    operator_id INTEGER NOT NULL,
    brand TEXT NOT NULL DEFAULT '',
    bus_number TEXT NOT NULL UNIQUE,
    bus_type TEXT NOT NULL,
    seat_capacity INTEGER NOT NULL CHECK(seat_capacity > 0),
    FOREIGN KEY(operator_id) REFERENCES bus_operators(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS bus_schedules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bus_id INTEGER NOT NULL,
    origin TEXT NOT NULL,
    destination TEXT NOT NULL,
    departure_at TEXT NOT NULL,
    arrival_at TEXT NOT NULL,
    fare REAL NOT NULL CHECK(fare >= 0),
    FOREIGN KEY(bus_id) REFERENCES buses(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS bus_seats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    schedule_id INTEGER NOT NULL,
    seat_no TEXT NOT NULL,
    seat_class TEXT NOT NULL DEFAULT 'Economy',
    is_available INTEGER NOT NULL DEFAULT 1 CHECK(is_available IN (0,1)),
    UNIQUE(schedule_id, seat_no),
    FOREIGN KEY(schedule_id) REFERENCES bus_schedules(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS hotels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    destination_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    address TEXT,
    rating REAL CHECK(rating BETWEEN 0 AND 5),
    phone TEXT,
    UNIQUE(destination_id, name),
    FOREIGN KEY(destination_id) REFERENCES destinations(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS hotel_rooms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hotel_id INTEGER NOT NULL,
    room_no TEXT NOT NULL,
    room_type TEXT NOT NULL,
    price_per_night REAL NOT NULL CHECK(price_per_night >= 0),
    capacity INTEGER NOT NULL CHECK(capacity > 0),
    is_available INTEGER NOT NULL DEFAULT 1 CHECK(is_available IN (0,1)),
    UNIQUE(hotel_id, room_no),
    FOREIGN KEY(hotel_id) REFERENCES hotels(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS hotel_amenities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hotel_id INTEGER NOT NULL,
    amenity TEXT NOT NULL,
    UNIQUE(hotel_id, amenity),
    FOREIGN KEY(hotel_id) REFERENCES hotels(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS resorts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    destination_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    rating REAL CHECK(rating BETWEEN 0 AND 5),
    UNIQUE(destination_id, name),
    FOREIGN KEY(destination_id) REFERENCES destinations(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS resort_packages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resort_id INTEGER NOT NULL,
    package_name TEXT NOT NULL,
    duration_days INTEGER NOT NULL CHECK(duration_days > 0),
    price REAL NOT NULL CHECK(price >= 0),
    details TEXT,
    FOREIGN KEY(resort_id) REFERENCES resorts(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS tour_packages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    destination_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    duration_days INTEGER NOT NULL CHECK(duration_days > 0),
    price REAL NOT NULL CHECK(price >= 0),
    description TEXT,
    total_seats INTEGER NOT NULL DEFAULT 30 CHECK(total_seats >= 0),
    available_seats INTEGER NOT NULL DEFAULT 30 CHECK(available_seats >= 0),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0,1)),
    UNIQUE(destination_id, name),
    FOREIGN KEY(destination_id) REFERENCES destinations(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS tour_guides (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT,
    email TEXT UNIQUE,
    language TEXT,
    experience_years INTEGER NOT NULL DEFAULT 0 CHECK(experience_years >= 0)
)""",
"""CREATE TABLE IF NOT EXISTS guide_availability (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guide_id INTEGER NOT NULL,
    available_date TEXT NOT NULL,
    UNIQUE(guide_id, available_date),
    FOREIGN KEY(guide_id) REFERENCES tour_guides(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS medical_services (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    price REAL NOT NULL CHECK(price >= 0),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0,1))
)""",
"""CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_code TEXT UNIQUE,
    user_id INTEGER NOT NULL,
    booking_type TEXT NOT NULL CHECK(booking_type IN ('bus','hotel','resort','tour','insurance')),
    reference_id INTEGER NOT NULL,
    booking_date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    travel_date TEXT,
    seats_count INTEGER NOT NULL DEFAULT 1 CHECK(seats_count > 0),
    customer_name TEXT,
    phone_number TEXT,
    medical_service_id INTEGER,
    medical_fee REAL NOT NULL DEFAULT 0 CHECK(medical_fee >= 0),
    amount REAL NOT NULL CHECK(amount >= 0),
    status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','confirmed','cancelled','completed')),
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY(medical_service_id) REFERENCES medical_services(id) ON DELETE SET NULL
)""",
"""CREATE TABLE IF NOT EXISTS booking_passengers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL,
    full_name TEXT NOT NULL,
    age INTEGER CHECK(age >= 0),
    gender TEXT,
    document_no TEXT,
    FOREIGN KEY(booking_id) REFERENCES bookings(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL UNIQUE,
    transaction_id TEXT NOT NULL UNIQUE,
    method TEXT NOT NULL,
    amount REAL NOT NULL CHECK(amount >= 0),
    status TEXT NOT NULL CHECK(status IN ('pending','paid','failed','refunded')),
    paid_at TEXT,
    FOREIGN KEY(booking_id) REFERENCES bookings(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    destination_id INTEGER NOT NULL,
    rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
    comment TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, destination_id),
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY(destination_id) REFERENCES destinations(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS wishlist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    destination_id INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, destination_id),
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY(destination_id) REFERENCES destinations(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    message TEXT NOT NULL,
    is_read INTEGER NOT NULL DEFAULT 0 CHECK(is_read IN (0,1)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS insurance_plans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    coverage TEXT NOT NULL,
    price REAL NOT NULL CHECK(price >= 0),
    duration_days INTEGER NOT NULL CHECK(duration_days > 0)
)""",
"""CREATE TABLE IF NOT EXISTS advertisements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    image_path TEXT,
    target_url TEXT,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0,1))
)""",
"""CREATE TABLE IF NOT EXISTS premium_plans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    price REAL NOT NULL CHECK(price >= 0),
    duration_days INTEGER NOT NULL CHECK(duration_days > 0),
    benefits TEXT NOT NULL
)""",
"""CREATE TABLE IF NOT EXISTS commissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vendor_id INTEGER NOT NULL,
    booking_id INTEGER NOT NULL,
    amount REAL NOT NULL CHECK(amount >= 0),
    rate REAL NOT NULL CHECK(rate >= 0),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(vendor_id) REFERENCES vendor_profiles(id) ON DELETE CASCADE,
    FOREIGN KEY(booking_id) REFERENCES bookings(id) ON DELETE CASCADE,
    UNIQUE(vendor_id, booking_id)
)""",
"""CREATE TABLE IF NOT EXISTS promotions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL,
    discount_percent REAL NOT NULL CHECK(discount_percent BETWEEN 0 AND 100),
    valid_from TEXT NOT NULL,
    valid_until TEXT NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0,1))
)"""
]

INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_dest_country_city ON destinations(country, city)",
    "CREATE INDEX IF NOT EXISTS idx_bus_schedule_route ON bus_schedules(origin, destination)",
    "CREATE INDEX IF NOT EXISTS idx_bookings_user ON bookings(user_id)",
    "CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(user_id, is_read)",
    "CREATE INDEX IF NOT EXISTS idx_reviews_destination ON reviews(destination_id)",
]

# ---------------------------------------------------------------------------
# Lightweight migrations
# ---------------------------------------------------------------------------
# `CREATE TABLE IF NOT EXISTS` above only helps on a brand-new database file.
# Anyone who already ran the older version of the app has a safevoyage.db
# on disk without the newer Smart Tour BD columns. Rather than force a
# database wipe, each ALTER TABLE below is attempted individually and a
# "duplicate column" failure (meaning it was already applied) is ignored.
MIGRATIONS = [
    "ALTER TABLE buses ADD COLUMN brand TEXT NOT NULL DEFAULT ''",
    "ALTER TABLE tour_packages ADD COLUMN total_seats INTEGER NOT NULL DEFAULT 30",
    "ALTER TABLE tour_packages ADD COLUMN available_seats INTEGER NOT NULL DEFAULT 30",
    "ALTER TABLE tour_packages ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1",
    "ALTER TABLE bookings ADD COLUMN booking_code TEXT",
    "ALTER TABLE bookings ADD COLUMN seats_count INTEGER NOT NULL DEFAULT 1",
    "ALTER TABLE bookings ADD COLUMN customer_name TEXT",
    "ALTER TABLE bookings ADD COLUMN phone_number TEXT",
    "ALTER TABLE bookings ADD COLUMN medical_service_id INTEGER",
    "ALTER TABLE bookings ADD COLUMN medical_fee REAL NOT NULL DEFAULT 0",
]
