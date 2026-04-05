CREATE TABLE parking_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE parking_spaces (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    zone TEXT NOT NULL,
    is_available INTEGER NOT NULL
);

CREATE TABLE reservations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    car_number TEXT NOT NULL,
    reservation_start TEXT NOT NULL,
    reservation_end TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'PENDING_ADMIN_CONFIRMATION'
);
