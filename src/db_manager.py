from typing import Any
import psycopg2


class DBManager:
    """Класс для подключения к БД PostgreSQL и выполнения аналитических запросов."""

    def __init__(self, db_name: str, params: dict[str, str]) -> None:
        """Инициализация параметров подключения к базе данных."""
        self.__conn_params = {**params, "dbname": db_name}

    def _execute_query(
        self, query: str, query_params: tuple[Any, ...] | None = None
    ) -> list[tuple[Any, ...]]:
        """Вспомогательный метод для выполнения SELECT-запросов."""
        with psycopg2.connect(**self.__conn_params) as conn:
            with conn.cursor() as cur:
                cur.execute(query, query_params)
                return cur.fetchall()

    def get_countries_and_aeroplanes_count(self) -> list[tuple[str, int]]:
        """Получает список всех стран и количество самолётов в их воздушных пространствах."""
        query = """
            SELECT c.country_name, COUNT(a.aeroplane_id) AS aeroplanes_count
            FROM countries c
            LEFT JOIN aeroplanes a USING (country_id)
            GROUP BY c.country_name
            ORDER BY aeroplanes_count DESC
        """
        return self._execute_query(query)

    def get_all_aeroplanes(self) -> list[tuple[Any, ...]]:
        """Получает список всех воздушных судов с указанием страны их нахождения."""
        query = """
            SELECT c.country_name, a.callsign, a.origin_country, a.baro_altitude, a.velocity
            FROM aeroplanes a
            JOIN countries c USING (country_id)
        """
        return self._execute_query(query)

    def get_avg_speed(self) -> float:
        """Получает среднюю скорость по всем самолётам."""
        query = "SELECT AVG(velocity) FROM aeroplanes WHERE velocity > 0"
        result = self._execute_query(query)
        if result and result[0][0] is not None:
            return round(float(result[0][0]), 2)
        return 0.0

    def get_aeroplanes_with_higher_speed(self) -> list[tuple[Any, ...]]:
        """Получает список всех самолётов, у которых скорость выше средней."""
        query = """
            SELECT c.country_name, a.callsign, a.origin_country, a.baro_altitude, a.velocity
            FROM aeroplanes a
            JOIN countries c USING (country_id)
            WHERE a.velocity > (SELECT AVG(velocity) FROM aeroplanes WHERE velocity > 0)
            ORDER BY a.velocity DESC
        """
        return self._execute_query(query)

    def get_aeroplanes_with_keyword(self, keyword: str) -> list[tuple[Any, ...]]:
        """Получает список всех самолётов, в позывном которых содержится переданное слово."""
        query = """
            SELECT c.country_name, a.callsign, a.origin_country, a.baro_altitude, a.velocity
            FROM aeroplanes a
            JOIN countries c USING (country_id)
            WHERE a.callsign ILIKE %s
        """
        return self._execute_query(query, (f"%{keyword.strip()}%",))
