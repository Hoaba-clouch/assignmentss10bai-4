# API Kiểm tra mã vận đơn

## 1. Giới thiệu

Bài tập này tập trung vào việc phân tích và triển khai một API tra cứu mã vận đơn sử dụng FastAPI và SQLAlchemy ORM, với mục tiêu chính là so sánh hiệu năng giữa hai phương thức truy vấn cơ sở dữ liệu: `.all()` và `.first()`. Mục tiêu là làm rõ sự đánh đổi về mặt hiệu năng (tốc độ, bộ nhớ RAM, tải trọng Database) khi kiểm tra sự tồn tại của một bản ghi, và chọn ra giải pháp tối ưu.

API được xây dựng để tra cứu thông tin vận đơn theo `shipment_id`.

## 2. Các chức năng đã làm

*   **API Tra cứu vận đơn**: `GET /shipments/{shipment_id}` cho phép đối tác tra cứu thông tin nhanh của một mã vận đơn.
*   **Tối ưu truy vấn**: Triển khai API sử dụng phương thức `.first()` của SQLAlchemy để đảm bảo hiệu suất tối ưu khi tìm kiếm một bản ghi duy nhất, giảm thiểu tải trọng bộ nhớ và Database.
*   **Xử lý lỗi RESTful**: Trả về mã trạng thái `404 Not Found` với thông báo rõ ràng khi `shipment_id` không tồn tại, tránh lộ Stack Trace.
*   **Xử lý bẫy dữ liệu hiệu năng**: Tích hợp chức năng tạo 100.000 bản ghi vận đơn giả lập để minh họa tình huống dữ liệu lớn, giúp dễ dàng nhận thấy sự khác biệt về hiệu năng giữa các giải pháp (mặc dù code chỉ triển khai giải pháp tối ưu).

## 3. Cấu trúc thư mục

```
.
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── schemas.py
└── README.md
```

## 4. Hướng dẫn cài đặt và chạy chương trình

### 4.1. Điều kiện tiên quyết

*   **Python 3.8+**: Đảm bảo bạn đã cài đặt Python trên hệ thống.
*   **MySQL Server**: Cần có một máy chủ MySQL đang chạy. Ghi nhớ các thông tin kết nối như host, user, password, và tên database.

### 4.2. Cài đặt môi trường

1.  **Clone repository**: (Giả định bạn đã clone mã nguồn về máy)
    ```bash
    git clone <your-repo-link>
    cd <your-repo-folder>
    ```

2.  **Tạo và kích hoạt môi trường ảo (khuyên dùng)**:
    ```bash
    python -m venv venv
    source venv/bin/activate  # Trên Linux/macOS
    # venv\Scripts\activate  # Trên Windows
    ```

3.  **Cài đặt các thư viện cần thiết**:
    ```bash
    pip install fastapi uvicorn "sqlalchemy[pymysql]" pymysql
    ```

### 4.3. Cấu hình Database

Ứng dụng đọc thông tin kết nối MySQL từ biến môi trường. Bạn cần thiết lập các biến này trước khi chạy ứng dụng:

*   `MYSQL_USER`: Tên người dùng MySQL (ví dụ: `root`)
*   `MYSQL_PASSWORD`: Mật khẩu người dùng MySQL (ví dụ: `password`)
*   `MYSQL_HOST`: Địa chỉ host của MySQL Server (ví dụ: `localhost` hoặc địa chỉ IP)
*   `MYSQL_DATABASE`: Tên database sẽ sử dụng (ví dụ: `shipment_db`). Database này sẽ được tạo tự động nếu chưa tồn tại hoặc bạn có thể tạo thủ công trước.

Ví dụ cài đặt biến môi trường (trên Linux/macOS):
```bash
export MYSQL_USER="root"
export MYSQL_PASSWORD="password"
export MYSQL_HOST="localhost"
export MYSQL_DATABASE="shipment_db"
```

Hoặc trên Windows (dùng `set` hoặc PowerShell):
```cmd
set MYSQL_USER=root
set MYSQL_PASSWORD=password
set MYSQL_HOST=localhost
set MYSQL_DATABASE=shipment_db
```

### 4.4. Chạy ứng dụng

Sau khi cấu hình biến môi trường, chạy ứng dụng FastAPI bằng Uvicorn:

```bash
uvicorn app.main:app --reload
```

Ứng dụng sẽ khởi động tại `http://127.0.0.1:8000`. Khi khởi động, nó sẽ tự động tạo bảng `shipments` và thêm 100.000 bản ghi giả lập vào cơ sở dữ liệu nếu chưa có.

## 5. Thử nghiệm API

Bạn có thể truy cập tài liệu Swagger UI tại `http://127.0.0.1:8000/docs` để tương tác với API.

### 5.1. Tra cứu vận đơn thành công (200 OK)

*   **Endpoint**: `GET http://127.0.0.1:8000/shipments/1` (hoặc bất kỳ ID nào từ 1 đến 100.000)
*   **Phản hồi ví dụ**:
    ```json
    {
      "status": "In Transit",
      "description": "Package 1 for customer XYZ. Tracking ID: S-1",
      "id": 1,
      "created_at": "2023-10-27T10:00:00.000000Z",
      "updated_at": "2023-10-27T10:00:00.000000Z"
    }
    ```

### 5.2. Tra cứu vận đơn không tìm thấy (404 Not Found)

*   **Endpoint**: `GET http://127.0.0.1:8000/shipments/999999` (một ID không tồn tại)
*   **Phản hồi ví dụ**:
    ```json
    {
      "detail": "Shipment with ID 999999 not found."
    }
    ```

## 6. Phân tích Input/Output

### 6.1. Input

*   **Tham số**: `shipment_id`
*   **Vị trí**: Path parameter trong URL.
*   **Kiểu dữ liệu**: `integer` (số nguyên dương).
*   **Mô tả**: Định danh duy nhất của mã vận đơn cần tra cứu.

### 6.2. Output thành công (200 OK)

Khi tìm thấy bản ghi, API trả về đối tượng JSON chứa thông tin chi tiết của vận đơn.

*   **Mã trạng thái**: `200 OK`
*   **Cấu trúc dữ liệu**: Một đối tượng JSON với các trường:
    *   `id` (integer): ID của vận đơn.
    *   `status` (string): Trạng thái hiện tại của vận đơn (ví dụ: "Pending", "In Transit", "Delivered").
    *   `description` (string, nullable): Mô tả chi tiết về vận đơn.
    *   `created_at` (datetime string): Thời gian tạo bản ghi vận đơn.
    *   `updated_at` (datetime string): Thời gian cập nhật gần nhất của bản ghi.

    Ví dụ:
    ```json
    {
      "id": 12345,
      "status": "Delivered",
      "description": "Package delivered to recipient.",
      "created_at": "2023-10-27T10:00:00Z",
      "updated_at": "2023-10-27T15:30:00Z"
    }
    ```

### 6.3. Output thất bại (404 Not Found)

Khi không tìm thấy bản ghi tương ứng với `shipment_id`, API trả về lỗi chuẩn RESTful.

*   **Mã trạng thái**: `404 Not Found`
*   **Cấu trúc dữ liệu**: Một đối tượng JSON với trường `detail` chứa thông báo lỗi.

    Ví dụ:
    ```json
    {
      "detail": "Shipment with ID 999999 not found."
    }
    ```

## 7. So sánh & Lựa chọn giải pháp tối ưu

Để tìm kiếm một bản ghi duy nhất theo ID, chúng ta so sánh hai giải pháp tiếp cận trong SQLAlchemy ORM:

| Tiêu chí so sánh                      | Giải pháp 1: Sử dụng `.all()` + lọc bằng Python             | Giải pháp 2: Sử dụng `.first()` trực tiếp từ DB             |
| :----------------------------------- | :-------------------------------------------------------- | :-------------------------------------------------------- |
| **Số lượng bản ghi bị kéo lên bộ nhớ RAM của Server** | Kéo toàn bộ 100.000 bản ghi từ database lên bộ nhớ RAM của ứng dụng Python. | Kéo tối đa 1 bản ghi từ database lên bộ nhớ RAM của ứng dụng Python (hoặc `None` nếu không tìm thấy). |
| **Câu lệnh SQL sinh ra gửi xuống MySQL (Có LIMIT hay không)** | `SELECT id, status, description, created_at, updated_at FROM shipments;` (Truy vấn toàn bộ bảng, KHÔNG có `LIMIT`). | `SELECT id, status, description, created_at, updated_at FROM shipments WHERE shipments.id = :id LIMIT 1;` (Truy vấn có điều kiện `WHERE` và `LIMIT 1`). |
| **Tốc độ xử lý khi dữ liệu phình to (Hiệu năng)** | **Rất chậm và kém hiệu quả.** Tốn nhiều thời gian và tài nguyên CPU/RAM cho việc:
    1.  Truyền tải lượng lớn dữ liệu (100.000 bản ghi) từ Database lên ứng dụng qua mạng.
    2.  Deserialization dữ liệu thô thành các đối tượng Python ORM.
    3.  Thực hiện vòng lặp/lọc trong Python để tìm kiếm bản ghi mong muốn. Rất dễ gây tràn bộ nhớ (OOM) hoặc làm chậm hệ thống khi số lượng bản ghi lớn. | **Rất nhanh và hiệu quả cao.** Database được tối ưu để tìm kiếm theo chỉ mục (`id` là `PRIMARY KEY`) và dừng lại ngay khi tìm thấy bản ghi đầu tiên nhờ `LIMIT 1`. Chỉ có một bản ghi duy nhất được truyền tải và xử lý, tiết kiệm tài nguyên mạng, CPU và RAM của ứng dụng. |
| **Bối cảnh phù hợp để ứng dụng**         | Chỉ phù hợp khi cần xử lý hoặc phân tích toàn bộ một tập dữ liệu **rất nhỏ** mà việc tải tất cả vào bộ nhớ là chấp nhận được và cần thiết cho các thao tác tiếp theo trong Python. **KHÔNG** phù hợp khi chỉ muốn tìm kiếm một bản ghi duy nhất. | **Lý tưởng nhất** khi cần tìm kiếm một bản ghi cụ thể, kiểm tra sự tồn tại của một bản ghi, hoặc khi bạn chỉ mong muốn nhận về một số lượng bản ghi giới hạn. Đây là phương pháp tối ưu cho truy vấn `GET /shipments/{shipment_id}`. |

### 7.1. Kết luận lựa chọn

Giải pháp sử dụng `.filter()` kết hợp `.first()` trực tiếp từ Database là phương án **tối ưu và được khuyến nghị** cho bài toán tra cứu một bản ghi duy nhất theo ID. Lý do chính bao gồm:

1.  **Tiết kiệm tài nguyên**: Giảm đáng kể lượng bộ nhớ RAM tiêu thụ trên Server ứng dụng và băng thông mạng giữa ứng dụng và Database, vì chỉ có một bản ghi duy nhất (hoặc không có gì) được truyền tải và xử lý.
2.  **Tải trọng Database thấp**: Database MySQL có thể tận dụng các chỉ mục (`PRIMARY KEY` trên cột `id`) để tìm kiếm siêu tốc và dừng lại ngay khi tìm thấy bản ghi đầu tiên nhờ `LIMIT 1`, thay vì quét và trả về toàn bộ bảng.
3.  **Tốc độ xử lý vượt trội**: Đảm bảo hiệu suất truy vấn cao ngay cả khi bảng dữ liệu phình to lên hàng trăm nghìn hoặc hàng triệu bản ghi, tránh tình trạng ứng dụng bị chậm hoặc crash do thiếu tài nguyên.
4.  **Tính rõ ràng của mã nguồn**: Mã nguồn thể hiện rõ ràng mục đích tìm kiếm một bản ghi duy nhất, dễ đọc và bảo trì hơn.

Việc sử dụng `.all()` trong trường hợp này sẽ dẫn đến lãng phí tài nguyên nghiêm trọng và làm suy giảm hiệu năng hệ thống một cách không cần thiết, đặc biệt khi đối mặt với lượng dữ liệu lớn như 100.000 bản ghi.