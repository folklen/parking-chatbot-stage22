
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


class ParkingSQLiteStore:
    def __init__(self, db_path: str = "parking.db"):
        self.db_path = db_path
        self._memory_connection: sqlite3.Connection | None = None
        if db_path == ":memory:":
            self._memory_connection = sqlite3.connect(":memory:")
            self._memory_connection.row_factory = sqlite3.Row
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        if self._memory_connection is not None:
            return self._memory_connection
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _initialize(self) -> None:
        if self.db_path != ":memory:" and Path(self.db_path).parent.as_posix() != ".":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

        conn = self._connect()
        with conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS parking_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS parking_spaces (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    zone TEXT NOT NULL,
                    is_available INTEGER NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS reservations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    car_number TEXT NOT NULL,
                    reservation_start TEXT NOT NULL,
                    reservation_end TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'PENDING_ADMIN_CONFIRMATION'
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS admin_requests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    reservation_id INTEGER NOT NULL,
                    channel TEXT NOT NULL,
                    message TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'PENDING',
                    admin_comment TEXT,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    resolved_at TEXT,
                    FOREIGN KEY (reservation_id) REFERENCES reservations(id)
                )
                """
            )
            conn.commit()
        self.seed_defaults()

    def seed_defaults(self) -> None:
        conn = self._connect()
        with conn:
            cursor = conn.cursor()
            defaults = {
                "working_hours": "Every day from 06:00 to 23:00.",
                "hourly_price": "3 EUR per hour.",
                "daily_price": "18 EUR per day.",
                "location": "12 Central Avenue, next to Terminal A.",
            }
            for key, value in defaults.items():
                cursor.execute(
                    "INSERT OR IGNORE INTO parking_settings(key, value) VALUES (?, ?)",
                    (key, value),
                )

            current_count = cursor.execute("SELECT COUNT(*) FROM parking_spaces").fetchone()[0]
            if current_count == 0:
                for zone, quantity in {"A": 3, "B": 2, "EV": 1}.items():
                    for _ in range(quantity):
                        cursor.execute(
                            "INSERT INTO parking_spaces(zone, is_available) VALUES (?, 1)",
                            (zone,),
                        )
            conn.commit()

    def get_setting(self, key: str) -> str | None:
        conn = self._connect()
        with conn:
            row = conn.execute(
                "SELECT value FROM parking_settings WHERE key = ?",
                (key,),
            ).fetchone()
        return row[0] if row else None

    def get_available_space_count(self) -> int:
        conn = self._connect()
        with conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM parking_spaces WHERE is_available = 1"
            ).fetchone()
        return int(row[0])

    def save_reservation(self, reservation: Any) -> int:
        conn = self._connect()
        with conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO reservations(
                    first_name,
                    last_name,
                    car_number,
                    reservation_start,
                    reservation_end,
                    status
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    reservation.first_name,
                    reservation.last_name,
                    reservation.car_number,
                    reservation.reservation_start,
                    reservation.reservation_end,
                    "PENDING_ADMIN_CONFIRMATION",
                ),
            )
            conn.commit()
            return int(cursor.lastrowid)

    def create_admin_request(self, reservation_id: int, channel: str, message: str) -> int:
        conn = self._connect()
        with conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO admin_requests(reservation_id, channel, message, status)
                VALUES (?, ?, ?, 'PENDING')
                """,
                (reservation_id, channel, message),
            )
            conn.commit()
            return int(cursor.lastrowid)

    def resolve_admin_request(self, request_id: int, status: str, admin_comment: str) -> None:
        conn = self._connect()
        with conn:
            conn.execute(
                """
                UPDATE admin_requests
                SET status = ?, admin_comment = ?, resolved_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (status, admin_comment, request_id),
            )
            request = conn.execute(
                "SELECT reservation_id FROM admin_requests WHERE id = ?",
                (request_id,),
            ).fetchone()
            if request is None:
                raise ValueError("Admin request not found.")

            conn.execute(
                "UPDATE reservations SET status = ? WHERE id = ?",
                (status, request["reservation_id"]),
            )
            conn.commit()

    def get_admin_request(self, request_id: int) -> dict[str, Any] | None:
        conn = self._connect()
        with conn:
            row = conn.execute(
                "SELECT * FROM admin_requests WHERE id = ?",
                (request_id,),
            ).fetchone()
        return dict(row) if row else None

    def get_reservation(self, reservation_id: int) -> dict[str, Any] | None:
        conn = self._connect()
        with conn:
            row = conn.execute(
                "SELECT * FROM reservations WHERE id = ?",
                (reservation_id,),
            ).fetchone()
        return dict(row) if row else None
