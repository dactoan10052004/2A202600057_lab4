# I. LÝ DO TỐI ƯU HÓA SYSTEM PROMPT

## 1. Bilingual Optimization
* **Tại sao:** Các mô hình LLM thường suy luận logic và hiểu instruction/tool usage ổn định hơn khi phần rule được viết bằng tiếng Anh. Đồng thời, cách này cũng giúp prompt gọn hơn so với việc mô tả toàn bộ bằng tiếng Việt.
* **Cách làm:** Viết phần vai trò, luật và capability bằng tiếng Anh, nhưng dùng directive mạnh để khóa đầu ra cuối cùng bằng tiếng Việt.

## 2. Absolute Directives
* **Tại sao:** Nếu câu lệnh quá mềm như "should" hoặc "please", mô hình có thể không tuân thủ nhất quán trong mọi tình huống.
* **Cách làm:** Dùng các từ khóa mạnh như **MUST**, **NEVER**, **ALWAYS** để tăng tính ổn định của hành vi: luôn hỏi đủ thông tin, luôn trả lời bằng tiếng Việt, không bịa dữ liệu, và luôn đưa bước tiếp theo cụ thể.

## 3. Tool Orchestration
* **Tại sao:** Agent cần hiểu đúng công cụ nào thật sự tồn tại trong code và mỗi tool nhận tham số gì, nếu không sẽ dễ sinh tool call sai schema.
* **Cách làm:** Trong thẻ `<capabilities>`, mô tả đúng 3 tool đang được bind trong code: `search_flights(origin, destination)`, `search_hotels(city, max_price_per_night)`, `calculate_budget(total_budget, expenses)`. `calculate_budget` chỉ nên được dùng sau khi đã có chi phí thực tế từ chuyến bay và/hoặc khách sạn.

## 4. Anti-Hallucination & Graceful Fallback
* **Tại sao:** Đây là lớp bảo vệ quan trọng khi dữ liệu mock không có kết quả hoặc khi người dùng đưa yêu cầu vượt ngoài dữ liệu sẵn có.
* **Cách làm:** Trong `<constraints>`, yêu cầu agent phải nói rõ "Hiện tại mình không tìm thấy..." thay vì tự bịa giá, giờ bay, tên khách sạn. Nếu ngân sách quá thấp, agent phải đưa ra phương án tiết kiệm thay vì chỉ từ chối.

## 5. Proactive Guidance - UX
* **Tại sao:** Người dùng thường không biết nên hỏi tiếp gì sau khi nhận một gợi ý du lịch. Nếu agent kết thúc quá mở, trải nghiệm sẽ bị đứt mạch.
* **Cách làm:** Giới hạn tối đa 2 lựa chọn để giảm cognitive load, đồng thời ép agent kết thúc bằng một câu hỏi định hướng hành động cụ thể thay vì hỏi chung chung như "Bạn nghĩ sao?".

## 6. Call Tools First (Giảm 1 vòng hỏi đáp)
* **Tại sao:** Khi user đã cung cấp đủ tham số tối thiểu (VD: đã có `origin` và `destination`), việc hỏi thêm ngay từ đầu thường làm tăng số lượt hội thoại và làm user có cảm giác agent “chưa làm gì”. Thực tế test cho thấy agent ưu tiên hỏi lại (ngày đi, số khách, ngân sách) trước và chưa gọi tool, dù tool có thể chạy được ngay.
* **Cách làm:** Bổ sung rule `2. GATHER INFO (CALL TOOLS FIRST)` để agent gọi tool ngay khi đủ schema nhằm lấy kết quả sơ bộ (grounding), sau đó mới hỏi các dữ liệu còn thiếu để lọc và chốt 1-2 lựa chọn cuối cùng.

## 7. Default Cheapest Selection (Không tự suy diễn “thuận tiện”)
* **Tại sao:** Nếu user không nêu ưu tiên về giờ bay/độ tiện lợi, model có thể tự chọn một chuyến “trông hợp lý” (ví dụ giờ đẹp) thay vì chuyến rẻ nhất, dẫn đến kết quả tư vấn và phần tính budget không tối ưu chi phí và thiếu tính nhất quán khi test.
* **Cách làm:** Thêm rule `3. DEFAULT CHOICE (CHEAPEST)` để mặc định chọn phương án rẻ nhất từ tool results (đặc biệt cho `search_flights`), chỉ ưu tiên tiêu chí khác khi user nói rõ.

## 8. Mandatory Budget Tool Usage (Không cộng tay khi đã có budget)
* **Tại sao:** Nếu user đã cung cấp ngân sách tổng và agent đã có chi phí chuyến bay/khách sạn từ tool results, việc tự cộng tay trong câu trả lời làm mất ý nghĩa của `calculate_budget` và khiến tiêu chí multi-step tool chaining chưa thật sự trọn vẹn.
* **Cách làm:** Bổ sung rule bắt buộc dùng `calculate_budget` khi đã có `total_budget` và các khoản chi cụ thể, thay vì để model tự tính thủ công trong phần trả lời.

## 9. Defensive Tool Handling (Logic ổn định hơn khi test)
* **Tại sao:** Nếu tool nhận input thiếu hoặc phát sinh lỗi ngoài ý muốn, agent nên trả về thông báo lỗi rõ ràng thay vì làm gián đoạn flow.
* **Cách làm:** Bọc logic chính của `search_flights`, `search_hotels`, `calculate_budget` trong xử lý lỗi và thêm validate cơ bản cho input; đồng thời sắp xếp kết quả theo hướng ưu tiên giá rẻ để hành vi nhất quán hơn với prompt.

## 10. Hotel Total Comes From Tool (Không tự nhân số đêm trong agent)
* **Tại sao:** Nếu `agent.py` tự lấy giá mỗi đêm rồi nhân với số đêm, phần orchestration đang làm thay công việc tính toán của tool. Điều này làm log khó đọc và khiến ranh giới trách nhiệm giữa agent và tool không còn rõ.
* **Cách làm:** Mở rộng `search_hotels` để nhận thêm `nights` và trả về luôn `tổng X đêm`. Sau đó `agent.py` chỉ đọc tổng tiền lưu trú từ output của tool để đưa vào `calculate_budget`, không tự nhân số đêm nữa.

## 11. Multi-City Parsing (Không lấy nhầm số đêm của chặng trước)
* **Tại sao:** Với input nhiều chặng như `Hồ Chí Minh 2 đêm, sau đó Phú Quốc 3 đêm`, nếu agent chỉ lấy số đêm đầu tiên trong câu thì sẽ áp sai `2 đêm` cho Phú Quốc, dẫn đến loop ép gọi tool lặp vô hạn.
* **Cách làm:** Parse itinerary theo thứ tự thành phố và map riêng `city -> nights`. Khi validate tool results, agent so từng thành phố với đúng số đêm của chính chặng đó; đồng thời ép tìm đủ các chặng bay liên tiếp trước khi gọi `calculate_budget`.

# Log kết quả từng test case:

## Case 1:
Bạn: Xin chào! Tôi đang muốn đi du lịch nhưng chưa biết đi đâu.

TravelBuddy đang suy nghĩ...
Trả lời trực tiếp 🗣️

TravelBuddy: Xin chào! Thật tuyệt khi bạn muốn đi du lịch! Bạn có thể cho mình biết thêm về sở thích, những điểm đến mà bạn đang nghĩ đến, hoặc thời gian và ngân sách dự kiến cho chuyến đi không? Điều đó sẽ giúp mình tìm kiếm những gợi ý phù hợp hơn cho bạn!
## Case 2:

Bạn: Tìm giúp tôi chuyến bay từ Hà Nội đi Đà Nẵng

TravelBuddy đang suy nghĩ...
Gọi tool: search_flights({'origin': 'Hà Nội', 'destination': 'Đà Nẵng'})
Trả lời trực tiếp 🗣️

TravelBuddy: Dưới đây là thông tin về các chuyến bay từ Hà Nội đi Đà Nẵng:

**Chuyến bay:**
1. **VietJet Air** | 08:30 - 09:50 | Hạng thường | 890.000đ
2. **Bamboo Airways** | 11:00 - 12:20 | Hạng thường | 1.200.000đ
3. **Vietnam Airlines** | 06:00 - 07:20 | Hạng thường | 1.450.000đ
4. **Vietnam Airlines** | 14:00 - 15:20 | Hạng thương gia | 2.800.000đ

Nếu bạn muốn đặt một vé, hãy cho mình biết thời gian cụ thể muốn đi hoặc nếu bạn cần thêm thông tin gì nhé!
## Case 3:

Bạn: Tôi ở Hà Nội, muốn đi Phú Quốc 2 đêm, budget 5 triệu. Tư vấn giúp!

TravelBuddy đang suy nghĩ...
Gọi tool: search_flights({'origin': 'Hà Nội', 'destination': 'Phú Quốc'})
Gọi tool: search_hotels({'city': 'Phú Quốc', 'nights': 2})
Gọi tool: calculate_budget({'total_budget': 5000000, 'expenses': 've_may_bay: 1100000, khach_san: 400000'})
Trả lời trực tiếp 🗣️

TravelBuddy: **Chuyến bay:**  
- VietJet Air | Khởi hành lúc 16:00 - Đến nơi lúc 18:15 | Giá: 1.100.000đ

**Khách sạn:**  
- 9Station Hostel | 2 sao | Dương Đông | rating 4.5 | Giá: 200.000đ/đêm | Tổng 2 đêm: 400.000đ

**Tổng chi phí ước tính:**  
- Chi phí chuyến bay: 1.100.000đ  
- Chi phí khách sạn: 400.000đ  
- **Tổng: 1.500.000đ**  
- **Còn lại ngân sách: 3.500.000đ**

**Gợi ý thêm:** Bạn có thể tận dụng ngân sách còn lại để tham gia một số hoạt động hoặc mua sắm tại Phú Quốc!

Bạn muốn mình giúp đặt vé máy bay hay khách sạn trước?
## Case 4:

Bạn: Tôi muốn đặt khách sạn

TravelBuddy đang suy nghĩ...
Trả lời trực tiếp 🗣️

TravelBuddy: Mình rất vui được giúp bạn! Bạn có thể cho mình biết thành phố bạn muốn đặt khách sạn, số đêm ở lại và ngân sách mỗi đêm không?

## Case 5:
Bạn: Giải giúp tôi bài tập lập trình Python về linked list

TravelBuddy đang suy nghĩ...
Trả lời trực tiếp 🗣️

TravelBuddy: TravelBuddy chỉ chuyên về du lịch thôi, mình không rành vấn đề này. Bạn có muốn mình tìm vé máy bay cho chuyến đi sắp tới không?
## Case 6:

Bạn: các loại chuyến bay từ Hà Nội đến Đà Nẵng

TravelBuddy đang suy nghĩ...
Gọi tool: search_flights({'origin': 'Hà Nội', 'destination': 'Đà Nẵng'})
Trả lời trực tiếp 🗣️

TravelBuddy: Dưới đây là một số chuyến bay từ Hà Nội đến Đà Nẵng:

1. **VietJet Air**: 08:30 - 09:50, hạng phổ thông, giá 890.000đ
2. **Bamboo Airways**: 11:00 - 12:20, hạng phổ thông, giá 1.200.000đ
3. **Vietnam Airlines**: 06:00 - 07:20, hạng phổ thông, giá 1.450.000đ
4. **Vietnam Airlines**: 14:00 - 15:20, hạng thương gia, giá 2.800.000đ

Bạn đang có dự định đi vào ngày nào? Hay bạn muốn biết thêm thông tin gì khác về chuyến bay này?

## Case 7:

Bạn: tôi ở Hà Nội, muốn đi Hồ Chí Minh 2 đêm, sau đó muốn đi Phú Quốc 2 đêm nữa, với budget là 20 triệu, tư vấn giúp tôi.

TravelBuddy đang suy nghĩ...
Gọi tool: search_flights({'origin': 'Hà Nội', 'destination': 'Hồ Chí Minh'})
Gọi tool: search_hotels({'city': 'Hồ Chí Minh', 'nights': 2})
Gọi tool: search_flights({'origin': 'Hồ Chí Minh', 'destination': 'Phú Quốc'})
Gọi tool: search_hotels({'city': 'Phú Quốc', 'nights': 2})
Gọi tool: calculate_budget({'total_budget': 20000000, 'expenses': 've_may_bay_chang_1:950000,khach_san_1:360000,ve_may_bay_chang_2:650000,khach_san_1_phu_quoc:400000'})
Trả lời trực tiếp 🗣️

TravelBuddy: Dưới đây là thông tin về chuyến đi của bạn:

**Chuyến bay từ Hà Nội đến Hồ Chí Minh:**
- **VietJet Air** | 07:30 - 09:40 | economy | **950.000đ**

**Khách sạn tại Hồ Chí Minh (2 đêm):**
- **The Common Room** | 2 sao | Quận 1 | rating 4.6 | **180.000đ/đêm** | **Tổng cộng 360.000đ**

**Chuyến bay từ Hồ Chí Minh đến Phú Quốc:**
- **VietJet Air** | 15:00 - 16:00 | economy | **650.000đ**

**Khách sạn tại Phú Quốc (2 đêm):**
- **9Station Hostel** | 2 sao | Dương Đông | rating 4.5 | **200.000đ/đêm** | **Tổng cộng 400.000đ**

**Tổng chi phí ước tính:** 2.360.000đ  
**Ngân sách còn lại của bạn:** 17.640.000đ

**Gợi ý thêm:** Bạn có thể sử dụng ngân sách còn lại để khám phá ẩm thực địa phương, mua hải sản tươi sống, hoặc tham gia các tour du lịch thú vị tại Phú Quốc.

Bạn muốn mình hỗ trợ đặt vé máy bay và khách sạn ngay không? Hoặc bạn có muốn thay đổi lựa chọn nào không?
