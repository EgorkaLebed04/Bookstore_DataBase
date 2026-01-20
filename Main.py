from sqlalchemy.exc import IntegrityError

import sqlalchemy
from sqlalchemy.orm import sessionmaker
import json

from Models import *
from UserData import *

def open_db():
    DSN = f"postgresql://{user}:{password}@{host}:{port}/{database}"

    engine = sqlalchemy.create_engine(DSN)

    create_tables(engine)

    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        with open('tests_data.json', 'r') as f:
            data = json.load(f)

        for record in data:
            try:
                model = {
                    'publisher': Publisher,
                    'book': Book,
                    'shop': Shop,
                    'stock': Stock,
                    'sale': Sale,
                }[record.get('model')]

                existing_record = session.query(model).filter_by(id=record.get('pk')).first()
                if existing_record:
                    print(f"Запись с ID {record['pk']} уже существует. Пропускаем.")
                    continue

                session.add(model(id=record.get('pk'), **record.get('fields')))

            except IntegrityError as e:
                if 'UniqueViolation' in str(e):
                    print(f"Ошибка: запись с ID {record['pk']} уже существует в базе данных")
                    session.rollback()
                else:
                    raise

            except Exception as e:
                print(f"Произошла ошибка при обработке записи: {str(e)}")
                session.rollback()

        session.commit()
        print("Данные успешно загружены")

    except FileNotFoundError:
        print("Файл с данными не найден")
    except json.JSONDecodeError:
        print("Ошибка декодирования JSON")
    finally:
        session.close()


def find_publisher():
    DSN = f"postgresql://{user}:{password}@{host}:{port}/{database}"
    engine = sqlalchemy.create_engine(DSN)
    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        search_query = input("Введите имя или ID издателя: ").strip()

        try:
            publisher_id = int(search_query)
            publisher = session.query(Publisher).filter_by(id=publisher_id).first()
        except ValueError:
            publisher = session.query(Publisher).filter_by(name=search_query).first()

        if not publisher:
            print("Издатель не найден")
            return

        sales = (
            session.query(
                Book,
                Shop,
                Sale,
                Sale
            )
            .join(Stock, Sale.id_stock == Stock.id)
            .join(Book, Stock.id_book == Book.id)
            .join(Shop, Stock.id_shop == Shop.id)
            .filter(Book.id_publisher == publisher.id)
            .all()
        )

        if not sales:
            print("Продажи для данного издателя не найдены")
            return

        print("\nРезультаты поиска:")
        print("--------------------------------------------------------------------------------------")
        print(f"{'Название книги':30} | {'Магазин':20} | {'Стоимость':10} | {'Дата'}")
        print("--------------------------------------------------------------------------------------")

        for sale in sales:
            print(f"{sale.Book.title:<30} | {sale.Shop.name:<20} | {sale.Sale.price:>10.2f} | {sale.Sale.date_sale.strftime('%d.%m.%Y')}")

    except Exception as e:
        print(f"Произошла ошибка: {str(e)}")
    finally:
        session.close()

open_db()
find_publisher()