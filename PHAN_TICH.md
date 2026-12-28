# Phân tích và thiết kế: Nguyễn Kim Price Filter CLI

## 1. Input / Output từng chức năng

| Chức năng | Input | Output khi hợp lệ | Trường hợp biên / lỗi |
|---|---|---|---|
| Xem danh mục | Không có | Các sản phẩm theo thứ tự giá rồi mã; cuối danh sách là `Có n sản phẩm` | Danh mục rỗng in `Có 0 sản phẩm` |
| Lọc trong khoảng | Giá từ, giá đến | Các sản phẩm có `low <= giá <= high` | Tính cả hai đầu; khoảng rỗng in 0; low > high báo `Khoảng giá không hợp lệ: ...` |
| Lọc dưới mức | Một mức giá | Các sản phẩm có giá nhỏ hơn hẳn mức nhập | Không có kết quả thì in 0 |
| Lọc từ mức trở lên | Một mức giá | Các sản phẩm có giá lớn hơn hoặc bằng mức nhập | Không có kết quả thì in 0 |
| Gợi ý ngân sách | Ngân sách | Sản phẩm đắt nhất không vượt ngân sách và sản phẩm rẻ nhất vượt ngân sách | Không tìm thấy phía nào thì in `không có`; danh mục rỗng thì cả hai không có |
| Thêm sản phẩm | Giá, mã NK + 4 chữ số, tên 1-40 ký tự | Thêm theo (giá, mã), in vị trí bắt đầu từ 1 | Giá sai, mã sai/trùng hoặc tên sai đều báo lỗi và không thêm |
| Thoát | Chọn 5 | In số sản phẩm hiện có và kết thúc | Không áp dụng |

Giá nhập là số nguyên 0..200.000.000; có thể nhập dấu chấm phân tách hàng nghìn. Mã được chuẩn hóa thành chữ hoa và tên được bỏ khoảng trắng thừa ở hai đầu trước khi kiểm tra.

## 2. Luồng chương trình

1. Khởi tạo danh mục mẫu và tập mã hiện có.
2. Lặp menu chính: xem danh mục, mở menu lọc, gợi ý ngân sách, thêm sản phẩm hoặc thoát.
3. Mỗi thao tác kiểm tra dữ liệu trong khối xử lý lỗi. Khi dữ liệu sai, in `Lỗi: ...` rồi quay lại menu, không làm dừng chương trình.
4. Menu lọc nhận lựa chọn 1-4. Lựa chọn 4 quay lại; lựa chọn ngoài phạm vi báo lỗi.
5. Khi thêm, kiểm tra toàn bộ dữ liệu trước khi chèn và cập nhật tập mã.

## 3. Các mốc bisect_left

Danh mục được sắp tăng dần theo tuple `(giá, mã, tên)`. Khi tìm điểm bắt đầu của một mức giá, dùng tuple một phần tử `(giá,)`. Python so sánh tuple theo thứ tự từ trái sang phải; nếu phần tử giá bằng nhau, tuple ngắn hơn đứng trước tuple dài hơn. Vì vậy `(3990000,)` đứng trước mọi sản phẩm có giá 3.990.000, bất kể mã và tên.

| Mốc tìm | Ý nghĩa | Vị trí (chỉ số 0-based) |
|---|---|---:|
| `bisect_left(catalog, (3_990_000,))` | Đầu nhóm giá 3.990.000 | 1 |
| `bisect_left(catalog, (4_000_000,))` | Vị trí đầu tiên có giá >= 4.000.000 | 3 |
| `bisect_left(catalog, (8_990_000,))` | Đầu nhóm giá 8.990.000 | 4 |
| `bisect_left(catalog, (9_000_000,))` | Vị trí đầu tiên có giá >= 9.000.000 | 6 |

- Khoảng [low, high]: lấy lát cắt từ `bisect_left(catalog, (low,))` đến `bisect_left(catalog, (high + 1,))`.
- Dưới price: lấy `catalog[:bisect_left(catalog, (price,))]`.
- Từ price trở lên: lấy `catalog[bisect_left(catalog, (price,)):]`.
- Gợi ý: mốc `bisect_left(catalog, (budget + 1,))`; phần tử ngay trước mốc là giá cao nhất <= ngân sách, phần tử tại mốc là giá thấp nhất > ngân sách.

## 4. Vì sao dùng giá đến + 1?

Giá là số nguyên. Mốc `high + 1` đặt ngay sau toàn bộ sản phẩm có giá đúng bằng high, nên lát cắt giữ được cả hai đầu của khoảng. Nếu dùng `bisect_right(catalog, (high,))`, tuple `(high,)` vẫn đứng trước tuple sản phẩm `(high, code, name)` do quy tắc tuple ngắn hơn đứng trước khi phần đầu bằng nhau. Vì vậy mốc đó không nhảy qua nhóm giá high và có thể loại mất sản phẩm đúng bằng giá đến. Có thể dùng `bisect_right(catalog, (high, chr(0), ...))` với khóa phụ phù hợp, nhưng mốc high + 1 đơn giản và rõ ràng hơn với giá nguyên.

## 5. Big-O

Gọi n là số sản phẩm, k là số sản phẩm được trả về:

- Mỗi lần tìm mốc bằng bisect: O(log n).
- Lọc bằng lát cắt: O(log n + k), do tạo list kết quả có k phần tử.
- Gợi ý ngân sách: O(log n), không duyệt danh mục.
- Thêm: tìm vị trí O(log n), nhưng chèn vào list phải dịch các phần tử phía sau, nên tổng O(n).
- Bộ nhớ phụ của kết quả lọc: O(k); các hàm truy vấn không dùng vòng lặp tự duyệt danh mục.
