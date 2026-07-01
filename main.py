from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI()

# Danh sách sản phẩm ban đầu được lưu tạm bằng list
products = [
    {"id": 1, "code": "SP001", "name": "Keyboard", "price": 500000, "stock": 10},
    {"id": 2, "code": "SP002", "name": "Mouse", "price": 300000, "stock": 5}
]

# Model dùng để kiểm tra dữ liệu gửi từ client
class ProductUpdate(BaseModel):
    code: str
    name: str = Field(..., min_length=1)   # Tên không được rỗng
    price: float = Field(..., gt=0)        # Giá phải lớn hơn 0
    stock: int = Field(..., ge=0)          # Tồn kho phải >= 0


# API cập nhật sản phẩm theo ID
@app.put("/products/{product_id}")
def update_product(product_id: int, data: ProductUpdate):

    # Biến tạm dùng để lưu sản phẩm tìm được
    product = None

    # ============================================
    # BƯỚC 1: Tìm sản phẩm theo product_id
    # Duyệt toàn bộ danh sách products.
    # Nếu tìm thấy sản phẩm có id trùng với product_id
    # thì gán vào biến product và dừng vòng lặp.
    # ============================================
    for item in products:
        if item["id"] == product_id:
            product = item
            break

    # ============================================
    # BƯỚC 2: Kiểm tra sản phẩm có tồn tại hay không
    # Nếu sau khi duyệt vẫn không tìm thấy
    # thì trả về lỗi 404.
    # ============================================
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    # ============================================
    # BƯỚC 3: Kiểm tra mã sản phẩm có bị trùng không
    # Duyệt toàn bộ danh sách.
    # Nếu code trùng với sản phẩm khác
    # (id khác product đang cập nhật)
    # thì trả về lỗi 400.
    # ============================================
    for item in products:
        if item["code"] == data.code and item["id"] != product_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Product code already exists"
            )

    # ============================================
    # BƯỚC 4: Cập nhật thông tin sản phẩm
    # Sau khi đã vượt qua tất cả điều kiện kiểm tra,
    # cập nhật dữ liệu mới vào sản phẩm.
    # ============================================
    product["code"] = data.code
    product["name"] = data.name
    product["price"] = data.price
    product["stock"] = data.stock

    # ============================================
    # BƯỚC 5: Trả về sản phẩm sau khi cập nhật
    # Client sẽ nhận được dữ liệu mới nhất.
    # ============================================
    return product