import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String

# Строка подключения (используем localhost, так как запускать будем прямо на сервере рядом с Docker)
PG_DSN = 'postgresql+asyncpg://swapi_user:swapi_pass@localhost:5432/swapi'

# Создаем асинхронный движок
engine = create_async_engine(PG_DSN, echo=True)
Session = async_sessionmaker(engine, expire_on_commit=False)

class Base(AsyncAttrs, DeclarativeBase):
    pass

class SwapiPeople(Base):
    __tablename__ = 'people'

    # В задании указано, что все поля — строковые (String). Первичный ключ — id.
    id: Mapped[str] = mapped_column(String, primary_key=True)
    birth_year: Mapped[str] = mapped_column(String)
    eye_color: Mapped[str] = mapped_column(String)
    films: Mapped[str] = mapped_column(String)
    gender: Mapped[str] = mapped_column(String)
    hair_color: Mapped[str] = mapped_column(String)
    height: Mapped[str] = mapped_column(String)
    homeworld: Mapped[str] = mapped_column(String)
    mass: Mapped[str] = mapped_column(String)
    name: Mapped[str] = mapped_column(String)
    skin_color: Mapped[str] = mapped_column(String)
    starships: Mapped[str] = mapped_column(String)
    vehicles: Mapped[str] = mapped_column(String)

async def init_db():
    async with engine.begin() as conn:
        # Для идемпотентности: удаляем старую таблицу, если она была, и создаем новую
        await conn.run_sync(Base.metadata.drop_all) # type: ignore
        await conn.run_sync(Base.metadata.create_all) # type: ignore
    print("Таблица people успешно создана!")

if __name__ == '__main__':
    asyncio.run(init_db())
