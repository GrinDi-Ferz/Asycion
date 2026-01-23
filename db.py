import sqlalchemy as sq
from sqlalchemy.orm import declarative_base
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

Base = declarative_base()


class Character(Base):
    __tablename__ = 'character'

    id = sq.Column(sq.Integer, primary_key=True)
    birth_year = sq.Column(sq.String)
    eye_color = sq.Column(sq.String)
    films = sq.Column(sq.String)
    gender = sq.Column(sq.String)
    hair_color = sq.Column(sq.String)
    height = sq.Column(sq.String)
    homeworld = sq.Column(sq.String)
    mass = sq.Column(sq.String)
    name = sq.Column(sq.String)
    skin_color = sq.Column(sq.String)
    species = sq.Column(sq.String)
    starships = sq.Column(sq.String)
    vehicles = sq.Column(sq.String)


class DbClass:
    def __init__(self, pg_url_connection):
        self.engine = create_async_engine(pg_url_connection, echo=True)
        self.DBSession = sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False
        )

    async def init_db(self):
        # Создает таблицы
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def upload_to_db(self, data_dict):
        async with self.DBSession() as session:
            # Получение количества существующих записей
            qty_before = await session.scalar(
                sq.select(sq.func.count(Character.id))
            )
            print('Кол-во было', qty_before)
            print('_' * 20)

            for data in data_dict:
                # Проверка, существует ли уже запись с этим именем
                existing = await session.scalar(
                    sq.select(Character).filter_by(name=data.get('name'))
                )
                if existing:
                    print(f"{data.get('name')} is existed")
                    continue
                new_data = Character(**data)
                session.add(new_data)

            await session.commit()

            # Проверка нового количества записей
            qty_after = await session.scalar(
                sq.select(sq.func.count(Character.id))
            )
            added = qty_after - qty_before
            print('_' * 20)
            print(f"{added} records were added")
            print('_' * 20)


    async def close(self):
        await self.engine.dispose()