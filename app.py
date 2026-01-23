import asyncio
import time
import aiohttp
import more_itertools
from get_inner_data import get_inner_data
from dict_template import template
from db import DbClass

URL = 'https://swapi.dev/api'

async def get_person(session, person_id):
    try:
        response = await session.get(f'{URL}/people/{person_id}')
        response.raise_for_status()
        response_json = await response.json()
        return await get_inner_data(session, response_json, template)
    except Exception as e:
        print(f"Error fetching person {person_id}: {e}")
        return None

def format_none(request_list):
    return [task for task in request_list if task is not None]

async def main():
    PG_DSN = 'postgresql+asyncpg://admin:1234@127.0.0.1:5435/asyncio'
    db = DbClass(PG_DSN)

    # Создаем таблицы перед загрузкой данных
    await db.init_db()

    # Запускаем сессию и загружаем данные
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False)) as session:
        for person_id_chunk in more_itertools.chunked(range(1, 100), 10):
            tasks = [get_person(session, person_id) for person_id in person_id_chunk]
            results = await asyncio.gather(*tasks)
            data_to_db = format_none(results)
            if data_to_db:
                await db.upload_to_db(data_to_db)

    # Закрываем соединение с базой
    await db.close()

if __name__ == "__main__":
    start_time = time.time()
    asyncio.run(main())
    print('working time', time.time() - start_time)

