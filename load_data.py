import asyncio
import aiohttp
import socket
from models import Session, SwapiPeople

BASE_URL = "https://swapi-node.vercel.app"


async def get_field(session, url, key):
    """Функция для одиночного пути (например, homeworld)"""
    if not url:
        return ""
    full_url = f"{BASE_URL}{url}" if url.startswith('/') else url
    async with session.get(full_url) as response:
        data = await response.json()
        fields_data = data.get("fields", data)
        return fields_data.get(key, "")


async def get_multiple_fields(session, urls, key):
    """Функция для массивов путей (films, starships, vehicles)"""
    if not urls:
        return ""
    tasks = [get_field(session, url, key) for url in urls]
    results = await asyncio.gather(*tasks)
    return ", ".join(results)


async def fetch_page(session, page):
    """Получение одной страницы со списком персонажей"""
    url = f"{BASE_URL}/api/people?page={page}&limit=10"
    async with session.get(url) as response:
        data = await response.json()
        return data.get("results", [])


async def process_character(session, char_data):
    """Обработка одного персонажа и всех его зависимых ссылок"""
    fields = char_data.get("fields", {})

    url = fields.get("url", "")
    char_id = str(url.strip('/').split('/')[-1])

    homeworld_task = get_field(session, fields.get("homeworld"), "name")
    films_task = get_multiple_fields(session, fields.get("films", []), "title")
    starships_task = get_multiple_fields(session, fields.get("starships", []), "starship_class")
    vehicles_task = get_multiple_fields(session, fields.get("vehicles", []), "name")

    homeworld, films, starships, vehicles = await asyncio.gather(
        homeworld_task, films_task, starships_task, vehicles_task
    )

    return SwapiPeople(
        id=char_id,
        birth_year=fields.get("birth_year", ""),
        eye_color=fields.get("eye_color", ""),
        films=films,
        gender=fields.get("gender", ""),
        hair_color=fields.get("hair_color", ""),
        height=fields.get("height", ""),
        homeworld=homeworld,
        mass=fields.get("mass", ""),
        name=fields.get("name", ""),
        skin_color=fields.get("skin_color", ""),
        starships=starships,
        vehicles=vehicles
    )


async def main():
    # Принудительно отключаем IPv6, ставим тайм-аут и ограничиваем пул соединений
    connector = aiohttp.TCPConnector(family=socket.AF_INET, limit=15)
    timeout = aiohttp.ClientTimeout(total=60)
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

    async with aiohttp.ClientSession(connector=connector, timeout=timeout, headers=headers) as http_session:
        print("Начинаем загрузку страниц...")
        page_tasks = [fetch_page(http_session, page) for page in range(1, 10)]
        pages = await asyncio.gather(*page_tasks)

        all_characters = []
        for page in pages:
            all_characters.extend(page)

        print(f"Получено персонажей из API: {len(all_characters)}. Обрабатываем ссылки (это займет немного времени)...")

        process_tasks = [process_character(http_session, char) for char in all_characters]
        people_models = await asyncio.gather(*process_tasks)

        print("Данные спарсены. Сохраняем в БД...")
        async with Session() as db_session:
            db_session.add_all(people_models)
            await db_session.commit()

        print("Успех! Все персонажи сохранены.")


if __name__ == '__main__':
    asyncio.run(main())
