import enum
from typing import List, Optional
from sqlalchemy import (
    create_engine, Column, ForeignKey, Table, Text, Boolean, String, Date, 
    Time, DateTime, Float, Integer, Enum
)
from sqlalchemy.orm import (
    column_property, DeclarativeBase, Mapped, mapped_column, relationship
)
from datetime import datetime as dt_datetime, time as dt_time, date as dt_date

class Base(DeclarativeBase):
    pass



# Tables definition for many-to-many relationships

# Tables definition
class Library(Base):
    __tablename__ = "library"
    id: Mapped[int] = mapped_column(primary_key=True)
    libraryId: Mapped[str] = mapped_column(String(100))
    name: Mapped[str] = mapped_column(String(100))
    location: Mapped[str] = mapped_column(String(100))

class Author(Base):
    __tablename__ = "author"
    id: Mapped[int] = mapped_column(primary_key=True)
    authorId: Mapped[str] = mapped_column(String(100))
    name: Mapped[str] = mapped_column(String(100))
    biography: Mapped[str] = mapped_column(String(100))

class Loan(Base):
    __tablename__ = "loan"
    id: Mapped[int] = mapped_column(primary_key=True)
    loanId: Mapped[str] = mapped_column(String(100))
    loanDate: Mapped[dt_date] = mapped_column(Date)
    dueDate: Mapped[dt_date] = mapped_column(Date)
    returnDate: Mapped[dt_date] = mapped_column(Date)
    book_id: Mapped[int] = mapped_column(ForeignKey("book.id"))
    member_id: Mapped[int] = mapped_column(ForeignKey("member.id"))

class Member(Base):
    __tablename__ = "member"
    id: Mapped[int] = mapped_column(primary_key=True)
    memberId: Mapped[str] = mapped_column(String(100))
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(100))
    membershipDate: Mapped[dt_date] = mapped_column(Date)

class Book(Base):
    __tablename__ = "book"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    isbn: Mapped[str] = mapped_column(String(100))
    publicationDate: Mapped[dt_date] = mapped_column(Date)
    copiesAvailable: Mapped[int] = mapped_column(Integer)
    writtenBy_id: Mapped[int] = mapped_column(ForeignKey("author.id"))
    library_id: Mapped[int] = mapped_column(ForeignKey("library.id"))


#--- Relationships of the library table
Library.contains: Mapped[List["Book"]] = relationship("Book", back_populates="library", foreign_keys=[Book.library_id])

#--- Relationships of the author table
Author.book_1: Mapped[List["Book"]] = relationship("Book", back_populates="writtenBy", foreign_keys=[Book.writtenBy_id])

#--- Relationships of the loan table
Loan.book: Mapped["Book"] = relationship("Book", back_populates="isLoanedIn", foreign_keys=[Loan.book_id])
Loan.member: Mapped["Member"] = relationship("Member", back_populates="borrows", foreign_keys=[Loan.member_id])

#--- Relationships of the member table
Member.borrows: Mapped[List["Loan"]] = relationship("Loan", back_populates="member", foreign_keys=[Loan.member_id])

#--- Relationships of the book table
Book.writtenBy: Mapped["Author"] = relationship("Author", back_populates="book_1", foreign_keys=[Book.writtenBy_id])
Book.library: Mapped["Library"] = relationship("Library", back_populates="contains", foreign_keys=[Book.library_id])
Book.isLoanedIn: Mapped[List["Loan"]] = relationship("Loan", back_populates="book", foreign_keys=[Loan.book_id])

# Database connection
DATABASE_URL = "sqlite:///Class_Diagram.db"  # SQLite connection
engine = create_engine(DATABASE_URL, echo=True)

# Create tables in the database
Base.metadata.create_all(engine, checkfirst=True)