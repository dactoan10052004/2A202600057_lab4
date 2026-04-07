from langchain_core.tools import tool

# ======================================================================
# MOCK DATA - Dữ liệu giả lập hệ thống du lịch
# Lưu ý: Giá cả có logic (VD: cuối tuần đắt hơn, hạng cao hơn đắt hơn)
# Sinh viên cần đọc hiểu data để debug test cases.
# ======================================================================

FLIGHTS_DB = {
    ("Hà Nội", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "07:20", "price": 1_450_000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "14:00", "arrival": "15:20", "price": 2_800_000, "class": "business"},
        {"airline": "VietJet Air", "departure": "08:30", "arrival": "09:50", "price": 890_000, "class": "economy"},
        {"airline": "Bamboo Airways", "departure": "11:00", "arrival": "12:20", "price": 1_200_000, "class": "economy"},
    ],
    ("Hà Nội", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "07:00", "arrival": "09:15", "price": 2_100_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "10:00", "arrival": "12:15", "price": 1_350_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "16:00", "arrival": "18:15", "price": 1_100_000, "class": "economy"},
    ],
    ("Hà Nội", "Hồ Chí Minh"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "08:10", "price": 1_600_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "07:30", "arrival": "09:40", "price": 950_000, "class": "economy"},
        {"airline": "Bamboo Airways", "departure": "12:00", "arrival": "14:10", "price": 1_300_000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "18:00", "arrival": "20:10", "price": 3_200_000, "class": "business"},
    ],
    ("Hồ Chí Minh", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "09:00", "arrival": "10:20", "price": 1_300_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "13:00", "arrival": "14:20", "price": 780_000, "class": "economy"},
    ],
    ("Hồ Chí Minh", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "08:00", "arrival": "09:00", "price": 1_100_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "15:00", "arrival": "16:00", "price": 650_000, "class": "economy"},
    ],
}


HOTELS_DB = {
    "Đà Nẵng": [
        {"name": "Mường Thanh Luxury", "stars": 5, "price_per_night": 1_800_000, "area": "Mỹ Khê", "rating": 4.5},
        {"name": "Sala Danang Beach", "stars": 4, "price_per_night": 1_200_000, "area": "Mỹ Khê", "rating": 4.3},
        {"name": "Fivitel Danang", "stars": 3, "price_per_night": 650_000, "area": "Sơn Trà", "rating": 4.1},
        {"name": "Memory Hostel", "stars": 2, "price_per_night": 250_000, "area": "Hải Châu", "rating": 4.6},
        {"name": "Christina's Homestay", "stars": 2, "price_per_night": 350_000, "area": "An Thượng", "rating": 4.7},
    ],
    "Phú Quốc": [
        {"name": "Vinpearl Resort", "stars": 5, "price_per_night": 3_500_000, "area": "Bãi Dài", "rating": 4.4},
        {"name": "Sol by Meliá", "stars": 4, "price_per_night": 1_500_000, "area": "Bãi Trường", "rating": 4.2},
        {"name": "Lahana Resort", "stars": 3, "price_per_night": 800_000, "area": "Dương Đông", "rating": 4.0},
        {"name": "9Station Hostel", "stars": 2, "price_per_night": 200_000, "area": "Dương Đông", "rating": 4.5},
    ],
    "Hồ Chí Minh": [
        {"name": "Rex Hotel", "stars": 5, "price_per_night": 2_800_000, "area": "Quận 1", "rating": 4.3},
        {"name": "Liberty Central", "stars": 4, "price_per_night": 1_400_000, "area": "Quận 1", "rating": 4.1},
        {"name": "Cochin Zen Hotel", "stars": 3, "price_per_night": 550_000, "area": "Quận 3", "rating": 4.4},
        {"name": "The Common Room", "stars": 2, "price_per_night": 180_000, "area": "Quận 1", "rating": 4.6},
    ],
}


def _format_vnd(amount: int) -> str:
    return f"{amount:,}".replace(",", ".") + "đ"


@tool
def search_flights(origin: str, destination: str) -> str:
    """
    Tìm kiếm các chuyến bay giữa hai thành phố.

    Tham số:
    - origin: thành phố khởi hành (VD: 'Hà Nội', 'Hồ Chí Minh')
    - destination: thành phố đến (VD: 'Đà Nẵng', 'Phú Quốc')

    Trả về danh sách chuyến bay với hãng, giờ bay, giá vé.
    Nếu không tìm thấy tuyến bay, trả về thông báo không có chuyến.
    """
    try:
        route = (origin.strip(), destination.strip())
        if not route[0] or not route[1]:
            return "Thiếu thông tin điểm đi hoặc điểm đến. Vui lòng cung cấp đầy đủ tên thành phố."

        flights = sorted(
            FLIGHTS_DB.get(route, []),
            key=lambda flight: (flight["price"], flight["departure"]),
        )
        if flights:
            lines = [f"Các chuyến bay từ {route[0]} đến {route[1]}:"]
            for idx, flight in enumerate(flights, start=1):
                lines.append(
                    f"{idx}. {flight['airline']} | {flight['departure']} - {flight['arrival']} | "
                    f"{flight['class']} | {_format_vnd(flight['price'])}"
                )
            return "\n".join(lines)

        reverse_route = (route[1], route[0])
        reverse_flights = sorted(
            FLIGHTS_DB.get(reverse_route, []),
            key=lambda flight: (flight["price"], flight["departure"]),
        )
        if reverse_flights:
            lines = [
                f"Không tìm thấy chuyến bay chiều đi từ {route[0]} đến {route[1]}.",
                f"Tuy nhiên có các chuyến chiều ngược lại từ {reverse_route[0]} đến {reverse_route[1]}:",
            ]
            for idx, flight in enumerate(reverse_flights, start=1):
                lines.append(
                    f"{idx}. {flight['airline']} | {flight['departure']} - {flight['arrival']} | "
                    f"{flight['class']} | {_format_vnd(flight['price'])}"
                )
            return "\n".join(lines)

        return f"Không tìm thấy chuyến bay từ {route[0]} đến {route[1]}."
    except Exception as exc:
        return f"Lỗi khi tìm chuyến bay: {exc}"


@tool
def search_hotels(
    city: str,
    nights: int = 1,
    max_price_per_night: int = 9_999_999_99,
) -> str:
    """
    Tìm kiếm khách sạn tại một thành phố, có thể lọc theo giá tối đa mỗi đêm.

    Tham số:
    - city: tên thành phố (VD: 'Đà Nẵng', 'Phú Quốc', 'Hồ Chí Minh')
    - nights: số đêm lưu trú, mặc định là 1
    - max_price_per_night: giá tối đa mỗi đêm (VND), mặc định không giới hạn

    Trả về danh sách khách sạn phù hợp với tên, số sao, giá, khu vực, rating.
    Mỗi lựa chọn sẽ bao gồm tổng chi phí lưu trú theo số đêm.
    """
    try:
        city = city.strip()
        if not city:
            return "Thiếu tên thành phố. Vui lòng cho biết nơi bạn muốn ở."
        if nights <= 0:
            return "Số đêm lưu trú phải lớn hơn 0."

        hotels = HOTELS_DB.get(city, [])
        filtered_hotels = [
            hotel for hotel in hotels if hotel["price_per_night"] <= max_price_per_night
        ]
        filtered_hotels.sort(
            key=lambda hotel: (hotel["price_per_night"], -hotel["rating"], hotel["name"])
        )

        if not filtered_hotels:
            return (
                f"Không tìm thấy khách sạn tại {city} với giá dưới "
                f"{_format_vnd(max_price_per_night)}. Hãy thử tăng ngân sách."
            )

        lines = [f"Các khách sạn phù hợp tại {city} cho {nights} đêm:"]
        for idx, hotel in enumerate(filtered_hotels, start=1):
            total_stay_cost = hotel["price_per_night"] * nights
            lines.append(
                f"{idx}. {hotel['name']} | {hotel['stars']} sao | {hotel['area']} | "
                f"rating {hotel['rating']} | {_format_vnd(hotel['price_per_night'])}/đêm | "
                f"tổng {nights} đêm: {_format_vnd(total_stay_cost)}"
            )
        return "\n".join(lines)
    except Exception as exc:
        return f"Lỗi khi tìm khách sạn: {exc}"


@tool
def calculate_budget(total_budget: int, expenses: str) -> str:
    """
    Tính toán ngân sách còn lại sau khi trừ các khoản chi phí.

    Tham số:
    - total_budget: tổng ngân sách ban đầu (VND)
    - expenses: chuỗi mô tả các khoản chi, mỗi khoản cách nhau bởi dấu phẩy,
      định dạng 'tên_khoản:số_tiền' (VD: 'vé_máy_bay:890000,khách_sạn:650000')

    Trả về bảng chi tiết các khoản chi và số tiền còn lại.
    Nếu vượt ngân sách, cảnh báo rõ ràng số tiền thiếu.
    """
    try:
        raw_entries = [entry.strip() for entry in expenses.split(",") if entry.strip()]
        if not raw_entries:
            return "Chuỗi expenses đang rỗng hoặc sai định dạng. Hãy dùng dạng tên_khoản:số_tiền."

        items = []
        for entry in raw_entries:
            if ":" not in entry:
                return (
                    f"Khoản chi '{entry}' không hợp lệ. "
                    "Hãy dùng định dạng tên_khoản:số_tiền."
                )

            name, amount_str = entry.split(":", 1)
            name = name.strip()
            amount_str = amount_str.strip()
            if not name or not amount_str:
                return (
                    f"Khoản chi '{entry}' không hợp lệ. "
                    "Hãy dùng định dạng tên_khoản:số_tiền."
                )

            try:
                amount = int(amount_str)
            except ValueError:
                return (
                    f"Số tiền của khoản '{name}' không hợp lệ: '{amount_str}'. "
                    "Vui lòng nhập số nguyên VND."
                )

            items.append((name, amount))

        total_expense = sum(amount for _, amount in items)
        remaining = total_budget - total_expense

        lines = ["Bảng chi phí:"]
        for name, amount in items:
            pretty_name = name.replace("_", " ").strip().title()
            lines.append(f"- {pretty_name}: {_format_vnd(amount)}")

        lines.append("---")
        lines.append(f"Tổng chi: {_format_vnd(total_expense)}")
        lines.append(f"Ngân sách: {_format_vnd(total_budget)}")

        if remaining < 0:
            lines.append(f"Vượt ngân sách {_format_vnd(abs(remaining))}! Cần điều chỉnh.")
        else:
            lines.append(f"Còn lại: {_format_vnd(remaining)}")

        return "\n".join(lines)
    except Exception as exc:
        return f"Lỗi khi tính ngân sách: {exc}"
