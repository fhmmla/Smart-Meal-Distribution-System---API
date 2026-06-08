from datetime import date
from typing import List
from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.openapi.docs import get_redoc_html
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field

app = FastAPI(
    title="Smart Meal Distribution System - Mock API",
    description="API untuk LKS SMK Jabar 2026 - Proteksi Bearer Token & Real Dummy Data",
    version="1.2.0",
    redoc_url=None,
    redoc_js_url="https://cdn.redoc.ly/redoc/latest/bundles/redoc.standalone.js"
)

# Inisialisasi Security Scheme untuk Bearer Token
security_scheme = HTTPBearer()


@app.get("/redoc", include_in_schema=False)
def custom_redoc():
    return get_redoc_html(
        openapi_url=app.openapi_url,
        title=f"{app.title} - ReDoc",
        redoc_js_url="https://cdn.redoc.ly/redoc/latest/bundles/redoc.standalone.js",
    )

# ==========================================
# 1. INITIAL DUMMY DATA (In-Memory State)
# ==========================================

DUMMY_USERS = {
    "admin_supplier": "password123",
    "cv_pangan": "rahasia2026"
}

# Token valid yang kita ijinkan (didapat setelah login sukses)
VALID_TOKENS = [
    "dummy-token-for-admin_supplier",
    "dummy-token-for-cv_pangan"
]

DUMMY_ORDER_ITEMS = {
    1: [
        {"itemName": "Beras Premium", "quantity": 100.0, "unit": "kg"},
        {"itemName": "Telur Ayam", "quantity": 500.0, "unit": "butir"}
    ]
}

DUMMY_ORDERS = [
    {
        "OrderId": 1,
        "OrderDate": date(2026, 6, 10),
        "SupplierName": "CV Pangan Sejahtera",
        "MaterialId": 101,
        "OrderQuantity": 100.00,
        "Unit": "kg",
        "Status": "Pending",
        "Notes": "Pesanan bahan baku utama pangan"
    }
]


# ==========================================
# 2. PYDANTIC SCHEMAS
# ==========================================

class LoginRequest(BaseModel):
    username: str = Field(..., examples=["admin_supplier"])
    password: str = Field(..., examples=["password123"])

class LoginResponse(BaseModel):
    message: str = Field(..., examples=["Login Berhasil"])
    token_type: str = Field(..., examples=["bearer"])
    access_token: str = Field(..., examples=["dummy-token-for-admin_supplier"])

class OrderListResponse(BaseModel):
    orderId: int = Field(..., examples=[1])
    supplierName: str = Field(..., examples=["CV Pangan Sejahtera"])
    orderDate: str = Field(..., examples=["2026-06-10"])
    status: str = Field(..., examples=["Pending"])

class OrderItemDetail(BaseModel):
    itemName: str = Field(..., examples=["Beras Premium"])
    quantity: float = Field(..., examples=[100.0])
    unit: str = Field(..., examples=["kg"])

class OrderDetailResponse(BaseModel):
    orderId: int = Field(..., examples=[1])
    supplierName: str = Field(..., examples=["CV Pangan Sejahtera"])
    status: str = Field(..., examples=["Pending"])
    items: List[OrderItemDetail]

class UpdateStatusRequest(BaseModel):
    status: str = Field(..., description="Pending, Diproses, atau Selesai", examples=["Diproses"])
    class Config:
        json_schema_extra = {"example": {"status": "Diproses"}}


# ==========================================
# 3. DEPENDENCY VALIDATION (Fungsi Proteksi)
# ==========================================

def verify_bearer_token(credentials: HTTPAuthorizationCredentials = Depends(security_scheme)):
    """
    Fungsi ini bertindak sebagai 'middleware/dependency' untuk memeriksa 
    apakah token yang dikirim di header valid atau tidak.
    """
    token = credentials.credentials
    if token not in VALID_TOKENS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token tidak valid atau Anda belum login",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return token


# ==========================================
# 4. ENDPOINTS API
# ==========================================

# 🔓 POST /auth/login -> Terbuka untuk umum (Tidak butuh token)
@app.post("/auth/login", response_model=LoginResponse, tags=["Authentication"])
def login_supplier(payload: LoginRequest):
    username = payload.username
    password = payload.password
    
    if username in DUMMY_USERS and DUMMY_USERS[username] == password:
        return {
            "message": "Login Berhasil",
            "token_type": "bearer",
            "access_token": f"dummy-token-for-{username}"
        }
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Username atau password salah"
    )


# 🔒 GET /orders -> Diproteksi (Wajib membawa token via Depends)
@app.get("/orders", response_model=List[OrderListResponse], tags=["Orders"])
def get_orders(token: str = Depends(verify_bearer_token)):
    response_data = []
    for order in DUMMY_ORDERS:
        response_data.append({
            "orderId": order["OrderId"],
            "supplierName": order["SupplierName"],
            "orderDate": order["OrderDate"].isoformat(),
            "status": order["Status"]
        })
    return response_data


# 🔒 GET /orders/{id} -> Diproteksi
@app.get("/orders/{order_id}", response_model=OrderDetailResponse, tags=["Orders"])
def get_order_detail(order_id: int, token: str = Depends(verify_bearer_token)):
    order = next((o for o in DUMMY_ORDERS if o["OrderId"] == order_id), None)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pesanan dengan ID {order_id} tidak ditemukan"
        )
    
    items = DUMMY_ORDER_ITEMS.get(order_id, [])
    
    return {
        "orderId": order["OrderId"],
        "supplierName": order["SupplierName"],
        "status": order["Status"],
        "items": items
    }


# 🔒 PUT /orders/{order_id}/status -> Diproteksi
@app.put("/orders/{order_id}/status", tags=["Orders"])
def update_order_status(order_id: int, payload: UpdateStatusRequest, token: str = Depends(verify_bearer_token)):
    allowed_status = ["Pending", "Diproses", "Selesai"]
    if payload.status not in allowed_status:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Status harus salah satu dari: {', '.join(allowed_status)}"
        )
        
    order = next((o for o in DUMMY_ORDERS if o["OrderId"] == order_id), None)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pesanan dengan ID {order_id} tidak ditemukan"
        )
    
    order["Status"] = payload.status
    
    return {
        "message": f"Status pesanan {order_id} berhasil diperbarui menjadi {payload.status}",
        "updatedOrderId": order_id,
        "newStatus": order["Status"]
    }