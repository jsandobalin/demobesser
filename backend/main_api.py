import uvicorn
import os, json
import time as time_module
import logging
from fastapi import Depends, FastAPI, HTTPException, Request, status, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from pydantic_classes import *
from sql_alchemy import *

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

############################################
#
#   Initialize the database
#
############################################

def init_db():
    SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/Class_Diagram.db")
    # Ensure local SQLite directory exists (safe no-op for other DBs)
    os.makedirs("data", exist_ok=True)
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False},
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True,
        echo=False
    )
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    return SessionLocal

app = FastAPI(
    title="Class_Diagram API",
    description="Auto-generated REST API with full CRUD operations, relationship management, and advanced features",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=[
        {"name": "System", "description": "System health and statistics"},
        {"name": "Library", "description": "Operations for Library entities"},
        {"name": "Library Relationships", "description": "Manage Library relationships"},
        {"name": "Author", "description": "Operations for Author entities"},
        {"name": "Author Relationships", "description": "Manage Author relationships"},
        {"name": "Loan", "description": "Operations for Loan entities"},
        {"name": "Loan Relationships", "description": "Manage Loan relationships"},
        {"name": "Member", "description": "Operations for Member entities"},
        {"name": "Member Relationships", "description": "Manage Member relationships"},
        {"name": "Member Methods", "description": "Execute Member methods"},
        {"name": "Book", "description": "Operations for Book entities"},
        {"name": "Book Relationships", "description": "Manage Book relationships"},
        {"name": "Book Methods", "description": "Execute Book methods"},
    ]
)

# Enable CORS for all origins (for development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Or restrict to ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

############################################
#
#   Middleware
#
############################################

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests and responses."""
    logger.info(f"Incoming request: {request.method} {request.url.path}")
    response = await call_next(request)
    logger.info(f"Response status: {response.status_code}")
    return response

# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time header to all responses."""
    start_time = time_module.time()
    response = await call_next(request)
    process_time = time_module.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

############################################
#
#   Exception Handlers
#
############################################

# Global exception handlers
@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Handle ValueError exceptions."""
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": "Bad Request",
            "message": str(exc),
            "detail": "Invalid input data provided"
        }
    )


@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    """Handle database integrity errors."""
    logger.error(f"Database integrity error: {exc}")

    # Extract more detailed error information
    error_detail = str(exc.orig) if hasattr(exc, 'orig') else str(exc)

    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={
            "error": "Conflict",
            "message": "Data conflict occurred",
            "detail": error_detail
        }
    )


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
    """Handle general SQLAlchemy errors."""
    logger.error(f"Database error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "message": "Database operation failed",
            "detail": "An internal database error occurred"
        }
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with consistent format."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail if isinstance(exc.detail, str) else "HTTP Error",
            "message": exc.detail,
            "detail": f"HTTP {exc.status_code} error occurred"
        }
    )

# Initialize database session
SessionLocal = init_db()
# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        logger.error("Database session rollback due to exception")
        raise
    finally:
        db.close()

############################################
#
#   Global API endpoints
#
############################################

@app.get("/", tags=["System"])
def root():
    """Root endpoint - API information"""
    return {
        "name": "Class_Diagram API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health", tags=["System"])
def health_check():
    """Health check endpoint for monitoring"""
    from datetime import datetime
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "database": "connected"
    }


@app.get("/statistics", tags=["System"])
def get_statistics(database: Session = Depends(get_db)):
    """Get database statistics for all entities"""
    stats = {}
    stats["library_count"] = database.query(Library).count()
    stats["author_count"] = database.query(Author).count()
    stats["loan_count"] = database.query(Loan).count()
    stats["member_count"] = database.query(Member).count()
    stats["book_count"] = database.query(Book).count()
    stats["total_entities"] = sum(stats.values())
    return stats


############################################
#
#   BESSER Action Language standard lib
#
############################################


async def BAL_size(sequence:list) -> int:
    return len(sequence)

async def BAL_is_empty(sequence:list) -> bool:
    return len(sequence) == 0

async def BAL_add(sequence:list, elem) -> None:
    sequence.append(elem)

async def BAL_remove(sequence:list, elem) -> None:
    sequence.remove(elem)

async def BAL_contains(sequence:list, elem) -> bool:
    return elem in sequence

async def BAL_filter(sequence:list, predicate) -> list:
    return [elem for elem in sequence if predicate(elem)]

async def BAL_forall(sequence:list, predicate) -> bool:
    for elem in sequence:
        if not predicate(elem):
            return False
    return True

async def BAL_exists(sequence:list, predicate) -> bool:
    for elem in sequence:
        if predicate(elem):
            return True
    return False

async def BAL_one(sequence:list, predicate) -> bool:
    found = False
    for elem in sequence:
        if predicate(elem):
            if found:
                return False
            found = True
    return found

async def BAL_is_unique(sequence:list, mapping) -> bool:
    mapped = [mapping(elem) for elem in sequence]
    return len(set(mapped)) == len(mapped)

async def BAL_map(sequence:list, mapping) -> list:
    return [mapping(elem) for elem in sequence]

async def BAL_reduce(sequence:list, reduce_fn, aggregator) -> any:
    for elem in sequence:
        aggregator = reduce_fn(aggregator, elem)
    return aggregator


############################################
#
#   Library functions
#
############################################

@app.get("/library/", response_model=None, tags=["Library"])
def get_all_library(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    from sqlalchemy.orm import joinedload

    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Library)
        library_list = query.all()

        # Serialize with relationships included
        result = []
        for library_item in library_list:
            item_dict = library_item.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)

            # Add many-to-many and one-to-many relationship objects (full details)
            book_list = database.query(Book).filter(Book.library_id == library_item.id).all()
            item_dict['contains'] = []
            for book_obj in book_list:
                book_dict = book_obj.__dict__.copy()
                book_dict.pop('_sa_instance_state', None)
                item_dict['contains'].append(book_dict)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Library).all()


@app.get("/library/count/", response_model=None, tags=["Library"])
def get_count_library(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Library entities"""
    count = database.query(Library).count()
    return {"count": count}


@app.get("/library/paginated/", response_model=None, tags=["Library"])
def get_paginated_library(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Library entities"""
    total = database.query(Library).count()
    library_list = database.query(Library).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": library_list
        }

    result = []
    for library_item in library_list:
        contains_ids = database.query(Book.id).filter(Book.library_id == library_item.id).all()
        item_data = {
            "library": library_item,
            "contains_ids": [x[0] for x in contains_ids]        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }


@app.get("/library/search/", response_model=None, tags=["Library"])
def search_library(
    database: Session = Depends(get_db)
) -> list:
    """Search Library entities by attributes"""
    query = database.query(Library)


    results = query.all()
    return results


@app.get("/library/{library_id}/", response_model=None, tags=["Library"])
async def get_library(library_id: int, database: Session = Depends(get_db)) -> Library:
    db_library = database.query(Library).filter(Library.id == library_id).first()
    if db_library is None:
        raise HTTPException(status_code=404, detail="Library not found")

    contains_ids = database.query(Book.id).filter(Book.library_id == db_library.id).all()
    response_data = {
        "library": db_library,
        "contains_ids": [x[0] for x in contains_ids]}
    return response_data



@app.post("/library/", response_model=None, tags=["Library"])
async def create_library(library_data: LibraryCreate, database: Session = Depends(get_db)) -> Library:


    db_library = Library(
        libraryId=library_data.libraryId,        name=library_data.name,        location=library_data.location        )

    database.add(db_library)
    database.commit()
    database.refresh(db_library)

    if library_data.contains:
        # Validate that all Book IDs exist
        for book_id in library_data.contains:
            db_book = database.query(Book).filter(Book.id == book_id).first()
            if not db_book:
                raise HTTPException(status_code=400, detail=f"Book with id {book_id} not found")

        # Update the related entities with the new foreign key
        database.query(Book).filter(Book.id.in_(library_data.contains)).update(
            {Book.library_id: db_library.id}, synchronize_session=False
        )
        database.commit()



    contains_ids = database.query(Book.id).filter(Book.library_id == db_library.id).all()
    response_data = {
        "library": db_library,
        "contains_ids": [x[0] for x in contains_ids]    }
    return response_data


@app.post("/library/bulk/", response_model=None, tags=["Library"])
async def bulk_create_library(items: list[LibraryCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Library entities at once"""
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_library = Library(
                libraryId=item_data.libraryId,                name=item_data.name,                location=item_data.location            )
            database.add(db_library)
            database.flush()  # Get ID without committing
            created_items.append(db_library.id)
        except Exception as e:
            errors.append({"index": idx, "error": str(e)})

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Library entities"
    }


@app.delete("/library/bulk/", response_model=None, tags=["Library"])
async def bulk_delete_library(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Library entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_library = database.query(Library).filter(Library.id == item_id).first()
        if db_library:
            database.delete(db_library)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Library entities"
    }

@app.put("/library/{library_id}/", response_model=None, tags=["Library"])
async def update_library(library_id: int, library_data: LibraryCreate, database: Session = Depends(get_db)) -> Library:
    db_library = database.query(Library).filter(Library.id == library_id).first()
    if db_library is None:
        raise HTTPException(status_code=404, detail="Library not found")

    setattr(db_library, 'libraryId', library_data.libraryId)
    setattr(db_library, 'name', library_data.name)
    setattr(db_library, 'location', library_data.location)
    if library_data.contains is not None:
        # Clear all existing relationships (set foreign key to NULL)
        database.query(Book).filter(Book.library_id == db_library.id).update(
            {Book.library_id: None}, synchronize_session=False
        )

        # Set new relationships if list is not empty
        if library_data.contains:
            # Validate that all IDs exist
            for book_id in library_data.contains:
                db_book = database.query(Book).filter(Book.id == book_id).first()
                if not db_book:
                    raise HTTPException(status_code=400, detail=f"Book with id {book_id} not found")

            # Update the related entities with the new foreign key
            database.query(Book).filter(Book.id.in_(library_data.contains)).update(
                {Book.library_id: db_library.id}, synchronize_session=False
            )
    database.commit()
    database.refresh(db_library)

    contains_ids = database.query(Book.id).filter(Book.library_id == db_library.id).all()
    response_data = {
        "library": db_library,
        "contains_ids": [x[0] for x in contains_ids]    }
    return response_data


@app.delete("/library/{library_id}/", response_model=None, tags=["Library"])
async def delete_library(library_id: int, database: Session = Depends(get_db)):
    db_library = database.query(Library).filter(Library.id == library_id).first()
    if db_library is None:
        raise HTTPException(status_code=404, detail="Library not found")
    database.delete(db_library)
    database.commit()
    return db_library





############################################
#
#   Author functions
#
############################################

@app.get("/author/", response_model=None, tags=["Author"])
def get_all_author(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    from sqlalchemy.orm import joinedload

    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Author)
        author_list = query.all()

        # Serialize with relationships included
        result = []
        for author_item in author_list:
            item_dict = author_item.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)

            # Add many-to-many and one-to-many relationship objects (full details)
            book_list = database.query(Book).filter(Book.writtenBy_id == author_item.id).all()
            item_dict['book_1'] = []
            for book_obj in book_list:
                book_dict = book_obj.__dict__.copy()
                book_dict.pop('_sa_instance_state', None)
                item_dict['book_1'].append(book_dict)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Author).all()


@app.get("/author/count/", response_model=None, tags=["Author"])
def get_count_author(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Author entities"""
    count = database.query(Author).count()
    return {"count": count}


@app.get("/author/paginated/", response_model=None, tags=["Author"])
def get_paginated_author(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Author entities"""
    total = database.query(Author).count()
    author_list = database.query(Author).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": author_list
        }

    result = []
    for author_item in author_list:
        book_1_ids = database.query(Book.id).filter(Book.writtenBy_id == author_item.id).all()
        item_data = {
            "author": author_item,
            "book_1_ids": [x[0] for x in book_1_ids]        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }


@app.get("/author/search/", response_model=None, tags=["Author"])
def search_author(
    database: Session = Depends(get_db)
) -> list:
    """Search Author entities by attributes"""
    query = database.query(Author)


    results = query.all()
    return results


@app.get("/author/{author_id}/", response_model=None, tags=["Author"])
async def get_author(author_id: int, database: Session = Depends(get_db)) -> Author:
    db_author = database.query(Author).filter(Author.id == author_id).first()
    if db_author is None:
        raise HTTPException(status_code=404, detail="Author not found")

    book_1_ids = database.query(Book.id).filter(Book.writtenBy_id == db_author.id).all()
    response_data = {
        "author": db_author,
        "book_1_ids": [x[0] for x in book_1_ids]}
    return response_data



@app.post("/author/", response_model=None, tags=["Author"])
async def create_author(author_data: AuthorCreate, database: Session = Depends(get_db)) -> Author:


    db_author = Author(
        authorId=author_data.authorId,        biography=author_data.biography,        name=author_data.name        )

    database.add(db_author)
    database.commit()
    database.refresh(db_author)

    if author_data.book_1:
        # Validate that all Book IDs exist
        for book_id in author_data.book_1:
            db_book = database.query(Book).filter(Book.id == book_id).first()
            if not db_book:
                raise HTTPException(status_code=400, detail=f"Book with id {book_id} not found")

        # Update the related entities with the new foreign key
        database.query(Book).filter(Book.id.in_(author_data.book_1)).update(
            {Book.writtenBy_id: db_author.id}, synchronize_session=False
        )
        database.commit()



    book_1_ids = database.query(Book.id).filter(Book.writtenBy_id == db_author.id).all()
    response_data = {
        "author": db_author,
        "book_1_ids": [x[0] for x in book_1_ids]    }
    return response_data


@app.post("/author/bulk/", response_model=None, tags=["Author"])
async def bulk_create_author(items: list[AuthorCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Author entities at once"""
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_author = Author(
                authorId=item_data.authorId,                biography=item_data.biography,                name=item_data.name            )
            database.add(db_author)
            database.flush()  # Get ID without committing
            created_items.append(db_author.id)
        except Exception as e:
            errors.append({"index": idx, "error": str(e)})

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Author entities"
    }


@app.delete("/author/bulk/", response_model=None, tags=["Author"])
async def bulk_delete_author(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Author entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_author = database.query(Author).filter(Author.id == item_id).first()
        if db_author:
            database.delete(db_author)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Author entities"
    }

@app.put("/author/{author_id}/", response_model=None, tags=["Author"])
async def update_author(author_id: int, author_data: AuthorCreate, database: Session = Depends(get_db)) -> Author:
    db_author = database.query(Author).filter(Author.id == author_id).first()
    if db_author is None:
        raise HTTPException(status_code=404, detail="Author not found")

    setattr(db_author, 'authorId', author_data.authorId)
    setattr(db_author, 'biography', author_data.biography)
    setattr(db_author, 'name', author_data.name)
    if author_data.book_1 is not None:
        # Clear all existing relationships (set foreign key to NULL)
        database.query(Book).filter(Book.writtenBy_id == db_author.id).update(
            {Book.writtenBy_id: None}, synchronize_session=False
        )

        # Set new relationships if list is not empty
        if author_data.book_1:
            # Validate that all IDs exist
            for book_id in author_data.book_1:
                db_book = database.query(Book).filter(Book.id == book_id).first()
                if not db_book:
                    raise HTTPException(status_code=400, detail=f"Book with id {book_id} not found")

            # Update the related entities with the new foreign key
            database.query(Book).filter(Book.id.in_(author_data.book_1)).update(
                {Book.writtenBy_id: db_author.id}, synchronize_session=False
            )
    database.commit()
    database.refresh(db_author)

    book_1_ids = database.query(Book.id).filter(Book.writtenBy_id == db_author.id).all()
    response_data = {
        "author": db_author,
        "book_1_ids": [x[0] for x in book_1_ids]    }
    return response_data


@app.delete("/author/{author_id}/", response_model=None, tags=["Author"])
async def delete_author(author_id: int, database: Session = Depends(get_db)):
    db_author = database.query(Author).filter(Author.id == author_id).first()
    if db_author is None:
        raise HTTPException(status_code=404, detail="Author not found")
    database.delete(db_author)
    database.commit()
    return db_author





############################################
#
#   Loan functions
#
############################################

@app.get("/loan/", response_model=None, tags=["Loan"])
def get_all_loan(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    from sqlalchemy.orm import joinedload

    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Loan)
        query = query.options(joinedload(Loan.member))
        query = query.options(joinedload(Loan.book))
        loan_list = query.all()

        # Serialize with relationships included
        result = []
        for loan_item in loan_list:
            item_dict = loan_item.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)
            if loan_item.member:
                related_obj = loan_item.member
                related_dict = related_obj.__dict__.copy()
                related_dict.pop('_sa_instance_state', None)
                item_dict['member'] = related_dict
            else:
                item_dict['member'] = None
            if loan_item.book:
                related_obj = loan_item.book
                related_dict = related_obj.__dict__.copy()
                related_dict.pop('_sa_instance_state', None)
                item_dict['book'] = related_dict
            else:
                item_dict['book'] = None


            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Loan).all()


@app.get("/loan/count/", response_model=None, tags=["Loan"])
def get_count_loan(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Loan entities"""
    count = database.query(Loan).count()
    return {"count": count}


@app.get("/loan/paginated/", response_model=None, tags=["Loan"])
def get_paginated_loan(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Loan entities"""
    total = database.query(Loan).count()
    loan_list = database.query(Loan).offset(skip).limit(limit).all()
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": loan_list
    }


@app.get("/loan/search/", response_model=None, tags=["Loan"])
def search_loan(
    database: Session = Depends(get_db)
) -> list:
    """Search Loan entities by attributes"""
    query = database.query(Loan)


    results = query.all()
    return results


@app.get("/loan/{loan_id}/", response_model=None, tags=["Loan"])
async def get_loan(loan_id: int, database: Session = Depends(get_db)) -> Loan:
    db_loan = database.query(Loan).filter(Loan.id == loan_id).first()
    if db_loan is None:
        raise HTTPException(status_code=404, detail="Loan not found")

    response_data = {
        "loan": db_loan,
}
    return response_data



@app.post("/loan/", response_model=None, tags=["Loan"])
async def create_loan(loan_data: LoanCreate, database: Session = Depends(get_db)) -> Loan:

    if loan_data.member is not None:
        db_member = database.query(Member).filter(Member.id == loan_data.member).first()
        if not db_member:
            raise HTTPException(status_code=400, detail="Member not found")
    else:
        raise HTTPException(status_code=400, detail="Member ID is required")
    if loan_data.book is not None:
        db_book = database.query(Book).filter(Book.id == loan_data.book).first()
        if not db_book:
            raise HTTPException(status_code=400, detail="Book not found")
    else:
        raise HTTPException(status_code=400, detail="Book ID is required")

    db_loan = Loan(
        returnDate=loan_data.returnDate,        loanDate=loan_data.loanDate,        loanId=loan_data.loanId,        dueDate=loan_data.dueDate,        member_id=loan_data.member,        book_id=loan_data.book        )

    database.add(db_loan)
    database.commit()
    database.refresh(db_loan)




    return db_loan


@app.post("/loan/bulk/", response_model=None, tags=["Loan"])
async def bulk_create_loan(items: list[LoanCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Loan entities at once"""
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item
            if not item_data.member:
                raise ValueError("Member ID is required")
            if not item_data.book:
                raise ValueError("Book ID is required")

            db_loan = Loan(
                returnDate=item_data.returnDate,                loanDate=item_data.loanDate,                loanId=item_data.loanId,                dueDate=item_data.dueDate,                member_id=item_data.member,                book_id=item_data.book            )
            database.add(db_loan)
            database.flush()  # Get ID without committing
            created_items.append(db_loan.id)
        except Exception as e:
            errors.append({"index": idx, "error": str(e)})

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Loan entities"
    }


@app.delete("/loan/bulk/", response_model=None, tags=["Loan"])
async def bulk_delete_loan(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Loan entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_loan = database.query(Loan).filter(Loan.id == item_id).first()
        if db_loan:
            database.delete(db_loan)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Loan entities"
    }

@app.put("/loan/{loan_id}/", response_model=None, tags=["Loan"])
async def update_loan(loan_id: int, loan_data: LoanCreate, database: Session = Depends(get_db)) -> Loan:
    db_loan = database.query(Loan).filter(Loan.id == loan_id).first()
    if db_loan is None:
        raise HTTPException(status_code=404, detail="Loan not found")

    setattr(db_loan, 'returnDate', loan_data.returnDate)
    setattr(db_loan, 'loanDate', loan_data.loanDate)
    setattr(db_loan, 'loanId', loan_data.loanId)
    setattr(db_loan, 'dueDate', loan_data.dueDate)
    if loan_data.member is not None:
        db_member = database.query(Member).filter(Member.id == loan_data.member).first()
        if not db_member:
            raise HTTPException(status_code=400, detail="Member not found")
        setattr(db_loan, 'member_id', loan_data.member)
    if loan_data.book is not None:
        db_book = database.query(Book).filter(Book.id == loan_data.book).first()
        if not db_book:
            raise HTTPException(status_code=400, detail="Book not found")
        setattr(db_loan, 'book_id', loan_data.book)
    database.commit()
    database.refresh(db_loan)

    return db_loan


@app.delete("/loan/{loan_id}/", response_model=None, tags=["Loan"])
async def delete_loan(loan_id: int, database: Session = Depends(get_db)):
    db_loan = database.query(Loan).filter(Loan.id == loan_id).first()
    if db_loan is None:
        raise HTTPException(status_code=404, detail="Loan not found")
    database.delete(db_loan)
    database.commit()
    return db_loan





############################################
#
#   Member functions
#
############################################

@app.get("/member/", response_model=None, tags=["Member"])
def get_all_member(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    from sqlalchemy.orm import joinedload

    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Member)
        member_list = query.all()

        # Serialize with relationships included
        result = []
        for member_item in member_list:
            item_dict = member_item.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)

            # Add many-to-many and one-to-many relationship objects (full details)
            loan_list = database.query(Loan).filter(Loan.member_id == member_item.id).all()
            item_dict['borrows'] = []
            for loan_obj in loan_list:
                loan_dict = loan_obj.__dict__.copy()
                loan_dict.pop('_sa_instance_state', None)
                item_dict['borrows'].append(loan_dict)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Member).all()


@app.get("/member/count/", response_model=None, tags=["Member"])
def get_count_member(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Member entities"""
    count = database.query(Member).count()
    return {"count": count}


@app.get("/member/paginated/", response_model=None, tags=["Member"])
def get_paginated_member(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Member entities"""
    total = database.query(Member).count()
    member_list = database.query(Member).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": member_list
        }

    result = []
    for member_item in member_list:
        borrows_ids = database.query(Loan.id).filter(Loan.member_id == member_item.id).all()
        item_data = {
            "member": member_item,
            "borrows_ids": [x[0] for x in borrows_ids]        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }


@app.get("/member/search/", response_model=None, tags=["Member"])
def search_member(
    database: Session = Depends(get_db)
) -> list:
    """Search Member entities by attributes"""
    query = database.query(Member)


    results = query.all()
    return results


@app.get("/member/{member_id}/", response_model=None, tags=["Member"])
async def get_member(member_id: int, database: Session = Depends(get_db)) -> Member:
    db_member = database.query(Member).filter(Member.id == member_id).first()
    if db_member is None:
        raise HTTPException(status_code=404, detail="Member not found")

    borrows_ids = database.query(Loan.id).filter(Loan.member_id == db_member.id).all()
    response_data = {
        "member": db_member,
        "borrows_ids": [x[0] for x in borrows_ids]}
    return response_data



@app.post("/member/", response_model=None, tags=["Member"])
async def create_member(member_data: MemberCreate, database: Session = Depends(get_db)) -> Member:


    db_member = Member(
        memberId=member_data.memberId,        email=member_data.email,        membershipDate=member_data.membershipDate,        name=member_data.name        )

    database.add(db_member)
    database.commit()
    database.refresh(db_member)

    if member_data.borrows:
        # Validate that all Loan IDs exist
        for loan_id in member_data.borrows:
            db_loan = database.query(Loan).filter(Loan.id == loan_id).first()
            if not db_loan:
                raise HTTPException(status_code=400, detail=f"Loan with id {loan_id} not found")

        # Update the related entities with the new foreign key
        database.query(Loan).filter(Loan.id.in_(member_data.borrows)).update(
            {Loan.member_id: db_member.id}, synchronize_session=False
        )
        database.commit()



    borrows_ids = database.query(Loan.id).filter(Loan.member_id == db_member.id).all()
    response_data = {
        "member": db_member,
        "borrows_ids": [x[0] for x in borrows_ids]    }
    return response_data


@app.post("/member/bulk/", response_model=None, tags=["Member"])
async def bulk_create_member(items: list[MemberCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Member entities at once"""
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_member = Member(
                memberId=item_data.memberId,                email=item_data.email,                membershipDate=item_data.membershipDate,                name=item_data.name            )
            database.add(db_member)
            database.flush()  # Get ID without committing
            created_items.append(db_member.id)
        except Exception as e:
            errors.append({"index": idx, "error": str(e)})

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Member entities"
    }


@app.delete("/member/bulk/", response_model=None, tags=["Member"])
async def bulk_delete_member(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Member entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_member = database.query(Member).filter(Member.id == item_id).first()
        if db_member:
            database.delete(db_member)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Member entities"
    }

@app.put("/member/{member_id}/", response_model=None, tags=["Member"])
async def update_member(member_id: int, member_data: MemberCreate, database: Session = Depends(get_db)) -> Member:
    db_member = database.query(Member).filter(Member.id == member_id).first()
    if db_member is None:
        raise HTTPException(status_code=404, detail="Member not found")

    setattr(db_member, 'memberId', member_data.memberId)
    setattr(db_member, 'email', member_data.email)
    setattr(db_member, 'membershipDate', member_data.membershipDate)
    setattr(db_member, 'name', member_data.name)
    if member_data.borrows is not None:
        # Clear all existing relationships (set foreign key to NULL)
        database.query(Loan).filter(Loan.member_id == db_member.id).update(
            {Loan.member_id: None}, synchronize_session=False
        )

        # Set new relationships if list is not empty
        if member_data.borrows:
            # Validate that all IDs exist
            for loan_id in member_data.borrows:
                db_loan = database.query(Loan).filter(Loan.id == loan_id).first()
                if not db_loan:
                    raise HTTPException(status_code=400, detail=f"Loan with id {loan_id} not found")

            # Update the related entities with the new foreign key
            database.query(Loan).filter(Loan.id.in_(member_data.borrows)).update(
                {Loan.member_id: db_member.id}, synchronize_session=False
            )
    database.commit()
    database.refresh(db_member)

    borrows_ids = database.query(Loan.id).filter(Loan.member_id == db_member.id).all()
    response_data = {
        "member": db_member,
        "borrows_ids": [x[0] for x in borrows_ids]    }
    return response_data


@app.delete("/member/{member_id}/", response_model=None, tags=["Member"])
async def delete_member(member_id: int, database: Session = Depends(get_db)):
    db_member = database.query(Member).filter(Member.id == member_id).first()
    if db_member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    database.delete(db_member)
    database.commit()
    return db_member



############################################
#   Member Method Endpoints
############################################




@app.post("/member/methods/register/", response_model=None, tags=["Member Methods"])
async def member_register(
    database: Session = Depends(get_db)
):
    """
    Execute the register class method on Member.
    This method operates on all Member entities or performs class-level operations.
    """
    try:
        # Capture stdout to include print outputs in the response
        import io
        import sys
        captured_output = io.StringIO()
        sys.stdout = captured_output


        # Method body not defined
        result = None

        # Restore stdout
        sys.stdout = sys.__stdout__
        output = captured_output.getvalue()

        # Handle result serialization
        if hasattr(result, '__iter__') and not isinstance(result, (str, dict)):
            # It's a list of entities
            result_data = []
            for item in result:
                if hasattr(item, '__dict__'):
                    item_dict = {k: v for k, v in item.__dict__.items() if not k.startswith('_')}
                    result_data.append(item_dict)
                else:
                    result_data.append(str(item))
            result = result_data
        elif hasattr(result, '__dict__'):
            result = {k: v for k, v in result.__dict__.items() if not k.startswith('_')}

        return {
            "class": "Member",
            "method": "register",
            "status": "executed",
            "result": result,
            "output": output if output else None
        }
    except Exception as e:
        sys.stdout = sys.__stdout__
        raise HTTPException(status_code=500, detail=f"Method execution failed: {str(e)}")




############################################
#
#   Book functions
#
############################################

@app.get("/book/", response_model=None, tags=["Book"])
def get_all_book(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    from sqlalchemy.orm import joinedload

    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Book)
        query = query.options(joinedload(Book.library))
        query = query.options(joinedload(Book.writtenBy))
        book_list = query.all()

        # Serialize with relationships included
        result = []
        for book_item in book_list:
            item_dict = book_item.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)
            if book_item.library:
                related_obj = book_item.library
                related_dict = related_obj.__dict__.copy()
                related_dict.pop('_sa_instance_state', None)
                item_dict['library'] = related_dict
            else:
                item_dict['library'] = None
            if book_item.writtenBy:
                related_obj = book_item.writtenBy
                related_dict = related_obj.__dict__.copy()
                related_dict.pop('_sa_instance_state', None)
                item_dict['writtenBy'] = related_dict
            else:
                item_dict['writtenBy'] = None

            # Add many-to-many and one-to-many relationship objects (full details)
            loan_list = database.query(Loan).filter(Loan.book_id == book_item.id).all()
            item_dict['isLoanedIn'] = []
            for loan_obj in loan_list:
                loan_dict = loan_obj.__dict__.copy()
                loan_dict.pop('_sa_instance_state', None)
                item_dict['isLoanedIn'].append(loan_dict)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Book).all()


@app.get("/book/count/", response_model=None, tags=["Book"])
def get_count_book(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Book entities"""
    count = database.query(Book).count()
    return {"count": count}


@app.get("/book/paginated/", response_model=None, tags=["Book"])
def get_paginated_book(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Book entities"""
    total = database.query(Book).count()
    book_list = database.query(Book).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": book_list
        }

    result = []
    for book_item in book_list:
        isLoanedIn_ids = database.query(Loan.id).filter(Loan.book_id == book_item.id).all()
        item_data = {
            "book": book_item,
            "isLoanedIn_ids": [x[0] for x in isLoanedIn_ids]        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }


@app.get("/book/search/", response_model=None, tags=["Book"])
def search_book(
    database: Session = Depends(get_db)
) -> list:
    """Search Book entities by attributes"""
    query = database.query(Book)


    results = query.all()
    return results


@app.get("/book/{book_id}/", response_model=None, tags=["Book"])
async def get_book(book_id: int, database: Session = Depends(get_db)) -> Book:
    db_book = database.query(Book).filter(Book.id == book_id).first()
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    isLoanedIn_ids = database.query(Loan.id).filter(Loan.book_id == db_book.id).all()
    response_data = {
        "book": db_book,
        "isLoanedIn_ids": [x[0] for x in isLoanedIn_ids]}
    return response_data



@app.post("/book/", response_model=None, tags=["Book"])
async def create_book(book_data: BookCreate, database: Session = Depends(get_db)) -> Book:

    if book_data.library is not None:
        db_library = database.query(Library).filter(Library.id == book_data.library).first()
        if not db_library:
            raise HTTPException(status_code=400, detail="Library not found")
    else:
        raise HTTPException(status_code=400, detail="Library ID is required")
    if book_data.writtenBy is not None:
        db_writtenBy = database.query(Author).filter(Author.id == book_data.writtenBy).first()
        if not db_writtenBy:
            raise HTTPException(status_code=400, detail="Author not found")
    else:
        raise HTTPException(status_code=400, detail="Author ID is required")

    db_book = Book(
        title=book_data.title,        isbn=book_data.isbn,        publicationDate=book_data.publicationDate,        copiesAvailable=book_data.copiesAvailable,        library_id=book_data.library,        writtenBy_id=book_data.writtenBy        )

    database.add(db_book)
    database.commit()
    database.refresh(db_book)

    if book_data.isLoanedIn:
        # Validate that all Loan IDs exist
        for loan_id in book_data.isLoanedIn:
            db_loan = database.query(Loan).filter(Loan.id == loan_id).first()
            if not db_loan:
                raise HTTPException(status_code=400, detail=f"Loan with id {loan_id} not found")

        # Update the related entities with the new foreign key
        database.query(Loan).filter(Loan.id.in_(book_data.isLoanedIn)).update(
            {Loan.book_id: db_book.id}, synchronize_session=False
        )
        database.commit()



    isLoanedIn_ids = database.query(Loan.id).filter(Loan.book_id == db_book.id).all()
    response_data = {
        "book": db_book,
        "isLoanedIn_ids": [x[0] for x in isLoanedIn_ids]    }
    return response_data


@app.post("/book/bulk/", response_model=None, tags=["Book"])
async def bulk_create_book(items: list[BookCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Book entities at once"""
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item
            if not item_data.library:
                raise ValueError("Library ID is required")
            if not item_data.writtenBy:
                raise ValueError("Author ID is required")

            db_book = Book(
                title=item_data.title,                isbn=item_data.isbn,                publicationDate=item_data.publicationDate,                copiesAvailable=item_data.copiesAvailable,                library_id=item_data.library,                writtenBy_id=item_data.writtenBy            )
            database.add(db_book)
            database.flush()  # Get ID without committing
            created_items.append(db_book.id)
        except Exception as e:
            errors.append({"index": idx, "error": str(e)})

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Book entities"
    }


@app.delete("/book/bulk/", response_model=None, tags=["Book"])
async def bulk_delete_book(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Book entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_book = database.query(Book).filter(Book.id == item_id).first()
        if db_book:
            database.delete(db_book)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Book entities"
    }

@app.put("/book/{book_id}/", response_model=None, tags=["Book"])
async def update_book(book_id: int, book_data: BookCreate, database: Session = Depends(get_db)) -> Book:
    db_book = database.query(Book).filter(Book.id == book_id).first()
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    setattr(db_book, 'title', book_data.title)
    setattr(db_book, 'isbn', book_data.isbn)
    setattr(db_book, 'publicationDate', book_data.publicationDate)
    setattr(db_book, 'copiesAvailable', book_data.copiesAvailable)
    if book_data.library is not None:
        db_library = database.query(Library).filter(Library.id == book_data.library).first()
        if not db_library:
            raise HTTPException(status_code=400, detail="Library not found")
        setattr(db_book, 'library_id', book_data.library)
    if book_data.writtenBy is not None:
        db_writtenBy = database.query(Author).filter(Author.id == book_data.writtenBy).first()
        if not db_writtenBy:
            raise HTTPException(status_code=400, detail="Author not found")
        setattr(db_book, 'writtenBy_id', book_data.writtenBy)
    if book_data.isLoanedIn is not None:
        # Clear all existing relationships (set foreign key to NULL)
        database.query(Loan).filter(Loan.book_id == db_book.id).update(
            {Loan.book_id: None}, synchronize_session=False
        )

        # Set new relationships if list is not empty
        if book_data.isLoanedIn:
            # Validate that all IDs exist
            for loan_id in book_data.isLoanedIn:
                db_loan = database.query(Loan).filter(Loan.id == loan_id).first()
                if not db_loan:
                    raise HTTPException(status_code=400, detail=f"Loan with id {loan_id} not found")

            # Update the related entities with the new foreign key
            database.query(Loan).filter(Loan.id.in_(book_data.isLoanedIn)).update(
                {Loan.book_id: db_book.id}, synchronize_session=False
            )
    database.commit()
    database.refresh(db_book)

    isLoanedIn_ids = database.query(Loan.id).filter(Loan.book_id == db_book.id).all()
    response_data = {
        "book": db_book,
        "isLoanedIn_ids": [x[0] for x in isLoanedIn_ids]    }
    return response_data


@app.delete("/book/{book_id}/", response_model=None, tags=["Book"])
async def delete_book(book_id: int, database: Session = Depends(get_db)):
    db_book = database.query(Book).filter(Book.id == book_id).first()
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    database.delete(db_book)
    database.commit()
    return db_book



############################################
#   Book Method Endpoints
############################################




@app.post("/book/methods/checkOut/", response_model=None, tags=["Book Methods"])
async def book_checkOut(
    database: Session = Depends(get_db)
):
    """
    Execute the checkOut class method on Book.
    This method operates on all Book entities or performs class-level operations.
    """
    try:
        # Capture stdout to include print outputs in the response
        import io
        import sys
        captured_output = io.StringIO()
        sys.stdout = captured_output


        # Method body not defined
        result = None

        # Restore stdout
        sys.stdout = sys.__stdout__
        output = captured_output.getvalue()

        # Handle result serialization
        if hasattr(result, '__iter__') and not isinstance(result, (str, dict)):
            # It's a list of entities
            result_data = []
            for item in result:
                if hasattr(item, '__dict__'):
                    item_dict = {k: v for k, v in item.__dict__.items() if not k.startswith('_')}
                    result_data.append(item_dict)
                else:
                    result_data.append(str(item))
            result = result_data
        elif hasattr(result, '__dict__'):
            result = {k: v for k, v in result.__dict__.items() if not k.startswith('_')}

        return {
            "class": "Book",
            "method": "checkOut",
            "status": "executed",
            "result": result,
            "output": output if output else None
        }
    except Exception as e:
        sys.stdout = sys.__stdout__
        raise HTTPException(status_code=500, detail=f"Method execution failed: {str(e)}")






############################################
# Maintaining the server
############################################
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)



