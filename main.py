import time
from src.api import AeroplanesAPI
from src.config import get_db_config
from src.db_creator import DBCreator
from src.db_manager import DBManager
from src.models import Aeroplane

COUNTRIES = [
    "Russia",
    "Spain",
    "Germany",
    "France",
    "Italy",
    "United Kingdom",
    "Turkey",
    "Canada",
    "Brazil",
    "Japan",
]


def main() -> None:
    """Основная функция сбора данных по странам, загрузки в БД и демонстрации DBManager."""
    db_name = "aeroplane_tracker"
    params = get_db_config()

    api = AeroplanesAPI()
    creator = DBCreator(db_name, params)

    print("Создаём базу данных и таблицы...")
    creator.create_database()
    creator.create_tables()

    for country in COUNTRIES:
        print(f"Получаем данные для страны: {country}...")
        country_data = api.get_country_data(country)
        if country_data:
            aeroplanes = Aeroplane.cast_to_object_list(country_data["states"])
            creator.insert_country_and_aeroplanes(country_data, aeroplanes)
            print(f" -> Сохранено самолётов: {len(aeroplanes)}")
        # Небольшая пауза, чтобы соблюдать правила Nominatim (не более 1 запроса в секунду)
        time.sleep(1.1)

    db_manager = DBManager(db_name, params)

    print("\n1. Количество самолётов по странам:")
    for country_name, count in db_manager.get_countries_and_aeroplanes_count():
        print(f" - {country_name}: {count}")

    all_planes = db_manager.get_all_aeroplanes()
    print(f"\n2. Всего загружено воздушных судов: {len(all_planes)}")
    for plane in all_planes[:5]:
        print(f" - В небе над {plane[0]} | Рейс: {plane[1]} | Страна рег.: {plane[2]} | Высота: {plane[3]} м | Скорость: {plane[4]} м/с")

    avg_speed = db_manager.get_avg_speed()
    print(f"\n3. Средняя скорость самолётов: {avg_speed} м/с")

    fast_planes = db_manager.get_aeroplanes_with_higher_speed()
    print(f"\n4. Самолётов со скоростью выше средней: {len(fast_planes)} (топ-5):")
    for plane in fast_planes[:5]:
        print(f" - В небе над {plane[0]} | Рейс: {plane[1]} | Скорость: {plane[4]} м/с")

    keyword = input("\n5. Введите символы позывного для поиска (например, AFL, RYR, DLH, ACA): ").strip()
    found_planes = db_manager.get_aeroplanes_with_keyword(keyword)
    print(f"Найдено самолётов по запросу '{keyword}': {len(found_planes)}")
    for plane in found_planes[:10]:
        print(f" - В небе над {plane[0]} | Рейс: {plane[1]} | Страна рег.: {plane[2]} | Скорость: {plane[4]} м/с")


if __name__ == "__main__":
    main()
