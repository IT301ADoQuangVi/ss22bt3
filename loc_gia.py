"""Lọc sản phẩm theo giá của Điện máy Nguyễn Kim."""
from bisect import bisect_left


def make_catalog():
    """Có sẵn. Dữ liệu mẫu đã xếp theo (giá, mã)."""
    return [(2490000, "NK1007", "Nồi chiên không dầu"), (3990000, "NK1002", "Máy lọc không khí"),
            (3990000, "NK1005", "Lò vi sóng"), (6490000, "NK1001", "Máy giặt 8kg"), (8990000, "NK1004", "Tủ lạnh 300L"),
            (8990000, "NK1008", "Điều hòa 1HP"), (12990000, "NK1003", "Tivi 55 inch"), (24990000, "NK1006", "Laptop văn phòng")]


def money(value):
    """Có sẵn. Định dạng giá tiền."""
    return "{:,}".format(value).replace(",", ".") + "đ"


def check_price(text):
    """Có sẵn. Kiểm tra và chuyển chuỗi giá thành số nguyên."""
    t = text.strip().replace(".", "")
    if not t.isdigit() or int(t) > 200000000:
        raise ValueError("Giá phải là số nguyên từ 0 đến 200000000")
    return int(t)


def in_range(catalog, low, high):
    """Trả list mới gồm sản phẩm có low <= giá <= high."""
    if low > high:
        raise ValueError("Khoảng giá không hợp lệ: %s - %s" % (money(low), money(high)))
    # Mốc (giá,) đứng trước mọi tuple sản phẩm có cùng giá.
    start = bisect_left(catalog, (low,))
    end = bisect_left(catalog, (high + 1,))
    return catalog[start:end]


def below(catalog, price):
    """Trả list mới gồm sản phẩm có giá nhỏ hơn price."""
    end = bisect_left(catalog, (price,))
    return catalog[:end]


def at_least(catalog, price):
    """Trả list mới gồm sản phẩm có giá lớn hơn hoặc bằng price."""
    start = bisect_left(catalog, (price,))
    return catalog[start:]


def suggest(catalog, budget):
    """Trả sản phẩm vừa túi tiền nhất và sản phẩm rẻ nhất vượt ngân sách."""
    # Mốc budget + 1 đặt sau mọi sản phẩm có giá đúng bằng budget.
    index = bisect_left(catalog, (budget + 1,))
    best = catalog[index - 1] if index > 0 else None
    next_product = catalog[index] if index < len(catalog) else None
    return best, next_product


def add_product(catalog, codes, price_text, code, name):
    """Kiểm tra và thêm sản phẩm theo thứ tự (giá, mã); trả sản phẩm và vị trí 0-based."""
    price = check_price(price_text)
    normalized_code = code.strip().upper()
    normalized_name = name.strip()

    if len(normalized_code) != 6 or not normalized_code.startswith("NK") or not normalized_code[2:].isascii() or not normalized_code[2:].isdigit():
        raise ValueError("Mã sản phẩm phải có dạng NK và 4 chữ số")
    if normalized_code in codes:
        raise ValueError("Mã sản phẩm đã có: %s" % normalized_code)
    if not 1 <= len(normalized_name) <= 40:
        raise ValueError("Tên sản phẩm phải có từ 1 đến 40 ký tự")

    product = (price, normalized_code, normalized_name)
    # Khóa (giá, mã) tìm đúng vị trí trong danh mục đang được sắp xếp.
    position = bisect_left(catalog, (price, normalized_code))
    catalog.insert(position, product)
    codes.add(normalized_code)
    return product, position
