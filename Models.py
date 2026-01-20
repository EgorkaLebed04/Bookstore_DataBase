import sqlalchemy as sq
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Publisher(Base):
    __tablename__ = 'publishers'

    id = sq.Column(sq.Integer, primary_key=True)
    name = sq.Column(sq.String(50), nullable=False, unique=True)

    def __str__(self):
        if self.name:
            return f'Publisher {self.id} {self.name}'
        else:
            return f'Publisher {self.id}'


class Book(Base):
    __tablename__ = 'book'

    id = sq.Column(sq.Integer, primary_key=True)
    title = sq.Column(sq.String(100), nullable=False)
    id_publisher = sq.Column(sq.Integer, sq.ForeignKey('publishers.id'), nullable=False)

    publisher = relationship(Publisher, backref='books')

    def __str__(self):
        if self.publisher:
            return f'Book {self.id} {self.title} {self.publisher.name}'
        else:
            return f'Book {self.id} {self.title}'


class Shop(Base):
    __tablename__ = 'shop'

    id = sq.Column(sq.Integer, primary_key=True)
    name = sq.Column(sq.String(50), nullable=False, unique=True)

    def __str__(self):
        if self.name:
            return f'Shop {self.id} {self.name}'
        else:
            return f'Shop {self.id}'


class Stock(Base):
    __tablename__ = 'stock'

    id = sq.Column(sq.Integer, primary_key=True)
    id_book = sq.Column(sq.Integer, sq.ForeignKey('book.id'), nullable=False)
    id_shop = sq.Column(sq.Integer, sq.ForeignKey('shop.id'), nullable=False)
    count = sq.Column(sq.Integer, nullable=False)

    book = relationship(Book, backref='stock')
    shop = relationship(Shop, backref='stock')

    def __str__(self):
        if self.book and self.shop:
            return f'Stock {self.id} {self.book.title} {self.shop.name} {self.count}'
        else:
            return f'Stock {self.id}'


class Sale(Base):
    __tablename__ = 'sale'

    id = sq.Column(sq.Integer, primary_key=True)
    price = sq.Column(sq.Float, nullable=False)
    date_sale = sq.Column(sq.DateTime, nullable=False)
    id_stock = sq.Column(sq.Integer, sq.ForeignKey('stock.id'), nullable=False)
    count = sq.Column(sq.Integer, nullable=False)

    stock = relationship(Stock, backref='sale')

    def __str__(self):
        if self.stock:
            return f'Sale {self.id} {self.stock.book.title} {self.stock.shop.name} {self.price} {self.date_sale} {self.count}'
        else:
            return f'Sale {self.id}'


def create_tables(engine):
    Base.metadata.create_all(engine)

def drop_tables(engine):
    Base.metadata.drop_all(engine)
