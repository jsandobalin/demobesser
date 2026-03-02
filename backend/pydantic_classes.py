from datetime import datetime, date, time
from typing import Any, List, Optional, Union, Set
from enum import Enum
from pydantic import BaseModel, field_validator


############################################
# Enumerations are defined here
############################################

############################################
# Classes are defined here
############################################
class LibraryCreate(BaseModel):
    libraryId: str
    name: str
    location: str
    contains: Optional[List[int]] = None  # 1:N Relationship


class AuthorCreate(BaseModel):
    authorId: str
    biography: str
    name: str
    book_1: Optional[List[int]] = None  # 1:N Relationship


class LoanCreate(BaseModel):
    returnDate: date
    loanDate: date
    loanId: str
    dueDate: date
    member: int  # N:1 Relationship (mandatory)
    book: int  # N:1 Relationship (mandatory)


class MemberCreate(BaseModel):
    memberId: str
    email: str
    membershipDate: date
    name: str
    borrows: Optional[List[int]] = None  # 1:N Relationship


class BookCreate(BaseModel):
    title: str
    isbn: str
    publicationDate: date
    copiesAvailable: int
    library: int  # N:1 Relationship (mandatory)
    isLoanedIn: Optional[List[int]] = None  # 1:N Relationship
    writtenBy: int  # N:1 Relationship (mandatory)


