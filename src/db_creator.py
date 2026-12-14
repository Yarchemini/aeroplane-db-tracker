from typing import Any
import psycopg2
from src.models import Aeroplane


class DBCreator:
    """Класс для создания базы данных, проектирования таблиц и их заполнения."""

    def __init__(self, db_name: str, params: dict[str, str]) -> None:
        """Инициализация имени БД и параметров подключения."""
        self.__db_name = db_name
        self.__params = params

    def create_database(self) -> None:
        """Создаёт новую базу данных PostgreSQL (пересоздаёт при наличии)."""
        conn = psycopg2.connect(dbname="postgres", **self.__params)
        conn.autocommit = True
        try:
            with conn.cursor() as cur:
                cur.execute(f"DROP DATABASE IF EXISTS {self.__db_name}")
                cur.execute(f"CREATE DATABASE {self.__db_name}")
        finally:
            conn.close()

    def create_tables(self) -> None:
        """Создаёт таблицы countries и aeroplanes в новой БД."""
        conn_params = {**self.__params, "dbname": self.__db_name}
        with psycopg2.connect(**conn_params) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE countries (
                        country_id SERIAL PRIMARY KEY,
                        country_name VARCHAR(100) UNIQUE NOT NULL,
                        lamin FLOAT NOT NULL,
                        lamax FLOAT NOT NULL,
                        lomin FLOAT NOT NULL,
                        lomax FLOAT NOT NULL
                    )
                """)
                cur.execute("""
                    CREATE TABLE aeroplanes (
                        aeroplane_id SERIAL PRIMARY KEY,
                        country_id INT REFERENCES countries(country_id) ON DELETE CASCADE,
                        icao24 VARCHAR(50),
                        callsign VARCHAR(50),
                        origin_country VARCHAR(100),
                        baro_altitude FLOAT,
                        velocity FLOAT
                    )
                """)

    def insert_country_and_aeroplanes(
        self, country_data: dict[str, Any], aeroplanes: list[Aeroplane]
    ) -> None:
        """Сохраняет данные о стране и список её самолётов в таблицы БД."""
        conn_params = {**self.__params, "dbname": self.__db_name}
        bounds = country_data["bounds"]
        with psycopg2.connect(**conn_params) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO countries (country_name, lamin, lamax, lomin, lomax)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING country_id
                    """,
                    (
                        country_data["country_name"],
                        bounds["lamin"],
                        bounds["lamax"],
                        bounds["lomin"],
                        bounds["lomax"],
                    ),
                )
                row = cur.fetchone()
                if not row:
                    return
                country_id = row[0]

                for plane in aeroplanes:
                    cur.execute(
                        """
                        INSERT INTO aeroplanes (
                            country_id, icao24, callsign, origin_country, baro_altitude, velocity
                        )
                        VALUES (%s, %s, %s, %s, %s, %s)
                        """,
                        (
                            country_id,
                            plane.icao24,
                            plane.callsign,
                            plane.origin_country,
                            plane.baro_altitude,
                            plane.velocity,
                        ),
                    )
