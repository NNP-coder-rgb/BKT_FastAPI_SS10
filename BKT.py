

from fastapi import FastAPI, HTTPException, status, Request
from pydantic import BaseModel, Field

from typing import Optional, Any
from datetime import datetime, timezone
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

app = FastAPI()

tickets_db = [
    {"id": 1, "movie_name": "Doctor Strange 3", "room_code": "IMAX-01", "quantity": 2, "status": "confirmed", "created_at": "2026-07-01T19:00:00Z"},
    {"id": 2, "movie_name": "Avatar 3", "room_code": "PREMIUM-02", "quantity": 1, "status": "confirmed", "created_at": "2026-07-01T20:15:00Z"}
]

class TicketCreate(BaseModel):
    movie_name: str
    room_code: str
    quantity: int
    status: Optional[str] = Field("confirmed")

class BaseResponse(BaseModel):
    status_code: int
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None
    timestamp: str
    path: str

def success_response(status_code: int, message: str, data: Any, error: str, path: str):
    return BaseResponse(
        status_code=status_code,
        message=message,
        data=data,
        error=error,
        timestamp=datetime.now().isoformat(),
        path=path
    )

def fail_response(status_code: int, message: str, data: Any = None, error: str = None, path: str = None):
    return JSONResponse(
        status_code=status_code,
        content={
            "statusCode": status_code,
            "message": message,
            "data": data,
            "error": error,
            "timestamp": datetime.now().isoformat(),
            "path": path
        }
    )

@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exception: HTTPException):
    return fail_response(
        status_code=exception.status_code,
        message=exception.detail,
        error="Failed",
        path=request.url.path
    )

@app.exception_handler(Exception)
def global_exception_handler(request: Request, exception: Exception):
    return fail_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Loi he thong",
            error=str(exception),
            path=request.url.path
        ) 

@app.exception_handler(RequestValidationError)
def validation_exception_handler(request:Request, exception: RequestValidationError):
    return fail_response(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                message="Du lieu dau vao khong hop le",
                error=exception.errors(),
                path=request.url.path
            )  

@app.get("/tickets")
def get_tickets(request: Request):
    return success_response(
        status_code=status.HTTP_200_OK,
        message="Lay danh sach thanh cong",
        data=tickets_db,
        error=None,
        path=request.url.path
    )

@app.post("/tickets", status_code=status.HTTP_201_CREATED)
def create_ticket(create_ticket: TicketCreate, request: Request):
    ticket = next((t for t in tickets_db if t["room_code"] == create_ticket.room_code), None)
    if ticket:
        raise HTTPException(
            status_code=400,
            detail="Room code Exists"
        )

    new_ticket = {
        "id": len(tickets_db) + 1,
        "movie_name" : create_ticket.movie_name,
        "room_code" : create_ticket.room_code,
        "quantity" : create_ticket.quantity,
        "status": create_ticket.status,
        "create_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    }

    tickets_db.append(new_ticket)
    return success_response(
        status_code=status.HTTP_201_CREATED,
        message="Tao thanh cong",
        data=new_ticket,
        error=None,
        path=request.url.path
    )


@app.delete("/tickets/{ticket_id}")
def delete_ticket(ticket_id: int, request: Request):
    ticket = next((t for t in tickets_db if t["id"] == ticket_id), None)
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Not Found"
        )

    tickets_db.remove(ticket)
    return success_response(
            status_code=status.HTTP_200_OK,
            message="Xoa thanh cong",
            data=ticket,
            error=None,
            path=request.url.path
        )