from configparser import ConfigParser


def get_db_config(filename: str = "database.ini", section: str = "postgresql") -> dict[str, str]:
    """Читает параметры подключения к PostgreSQL из конфигурационного файла."""
    parser = ConfigParser()
    parser.read(filename, encoding="utf-8")

    db_params: dict[str, str] = {}
    if parser.has_section(section):
        for key, value in parser.items(section):
            db_params[key] = value
    else:
        raise Exception(f"Секция [{section}] не найдена в файле {filename}.")

    return db_params
