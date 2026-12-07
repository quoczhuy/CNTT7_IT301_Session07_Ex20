# Phân tích và thiết kế: nút "Hoàn tác"

## 1. Input / Output

| Chức năng | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add_song(code, title)` | `code`: `str`, `title`: `str` (xóa khoảng trắng hai đầu, `code` in hoa) | Thêm `"MÃ - TÊN"` vào cuối danh sách phát, ghi nhật ký, trả:<br>`Đã thêm: <MÃ> - <TÊN>` | - **Bẫy 1 (mã đã có)**: trả `Bài <MÃ> đã có trong danh sách phát.`, không ghi nhật ký<br>- **Bẫy 4 (vượt `limit`)**: bỏ thao tác cũ nhất ở cuối nhật ký |
| `remove_song(code)` | `code`: `str` (xóa khoảng trắng hai đầu, in hoa) | Gỡ node có mã `code`, ghi nhật ký, trả:<br>`Đã bỏ: <MÃ> - <TÊN>` | - **Bẫy 1 (không tìm thấy)**: trả `Không tìm thấy bài <MÃ> trong danh sách phát.`, không ghi nhật ký<br>- **Bẫy 2 (bỏ đầu/giữa/cuối)**: cập nhật đúng `head`, `tail`, `size` |
| `undo()` | *(không có)* | Lấy thao tác gần nhất từ đầu nhật ký và đảo lại:<br>- `Đã hoàn tác thêm: <MÃ> - <TÊN>`<br>- `Đã hoàn tác bỏ: <MÃ> - <TÊN> (về vị trí <pos>)` | - **Bẫy 2**: trả bài về đúng đầu/giữa/cuối, sửa đúng `head`, `tail`, `size`<br>- **Bẫy 3 (nhật ký rỗng)**: `Không còn thao tác nào để hoàn tác.` (gỡ bài duy nhất thì `head = tail = None`)<br>- **Bẫy 5**: hoàn tác nhiều thao tác đan xen chính xác |
| `to_lines()` | *(không có)* | `list[str]` đánh số từ `1`: `["1. ZM001 - ...", ...]` | **Danh sách trống**: `["Danh sách phát đang trống."]` |

## 2. Thiết kế nhật ký thao tác

| Câu hỏi thiết kế | Quyết định | Lý do |
|---|---|---|
| Mỗi thao tác ghi những thông tin gì? | `action` (`"add"` hoặc `"remove"`), `song_value` (`"MÃ - TÊN"`), `position` (`int` tính từ `1` khi `"remove"`, `None` khi `"add"`). | Đủ thông tin để đảo ngược cả hai thao tác và in đúng thông báo `(về vị trí <pos>)`. |
| Các thao tác nối với nhau thế nào? | Dùng **danh sách liên kết đôi** (`_LogNode` có `prev` và `next`) với `_log_head` (mới nhất), `_log_tail` (cũ nhất) và `_log_size`. | Cho phép thao tác ở cả hai đầu đều đạt $O(1)$ mà không dùng `list`/`deque` của Python. |
| Thao tác mới thêm ở đầu nào, lấy ra ở đầu nào? | Đều ở **đầu nhật ký (`_log_head`)**. | Thao tác gần nhất luôn nằm ở đầu (nguyên lý LIFO), thêm và lấy đều $O(1)$. |
| Bỏ thao tác cũ nhất thế nào khi vượt limit? | Khi `_log_size > limit`, ngắt node cuối `_log_tail` bằng `_log_tail = _log_tail.prev` và đặt `_log_tail.next = None`. | Vì là danh sách liên kết đôi nên bỏ node cũ nhất ở cuối chỉ tốn $O(1)$, không cần duyệt từ đầu. |

Hình vẽ nhật ký sau ba thao tác ở bẫy 5 (`limit = 5`, ban đầu có `ZM001, ZM002, ZM003`, sau đó: bỏ `ZM002`, thêm `ZM004`, bỏ `ZM001`):

```text
_log_head                                                                                 _log_tail
   │                                                                                         │
   ▼                                                                                         ▼
[remove | ZM001 - Bình minh trên phố | pos=1] ◄──► [add | ZM004 - Phố cũ | pos=None] ◄──► [remove | ZM002 - Mưa đêm | pos=2]
```
*(Bên trái là các thao tác cũ hơn khi `limit = 5`: `add ZM003`, `add ZM002`, `add ZM001` — nhưng `log` đang minh họa 3 thao tác mới nhất ở đỉnh.)*

## 3. Hai phương án trả bài về chỗ cũ

| | Phương án 1 (Ghi vị trí `position` từ 1) | Phương án 2 (Ghi mã/tham chiếu bài đứng trước `prev_code`) |
|---|---|---|
| Thông tin phải ghi | Số nguyên `position` (`1..size`) | `prev_code` (hoặc `None` nếu đứng đầu) |
| Cách đưa bài về chỗ cũ | Đi `position - 2` bước từ `head` (hoặc chèn đầu nếu `position == 1`) | Tìm `prev_code` trong danh sách rồi chèn ngay sau node đó |
| Chi phí | $O(n)$ (duyệt tối đa `position - 2` bước) | $O(n)$ (tìm node có `prev_code`) |
| Trường hợp dễ sai | Không có nếu hoàn tác đúng thứ tự LIFO | Dễ sai khi `prev_code` bị xóa hoặc đổi chỗ ở thao tác khác trước đó, hoặc phải xử lý riêng khi danh sách trống |

Phương án được chọn và lý do:
Chọn **Phương án 1 (ghi `position` tính từ 1)**. Lý do: thông báo của `undo()` bắt buộc phải in `(về vị trí <pos>)` nên lưu sẵn `position` vừa khớp yêu cầu hiển thị, vừa xử lý đồng nhất cho mọi vị trí đầu/giữa/cuối mà không phụ thuộc vào việc bài đứng trước có còn tồn tại hay không.

Vì sao phương án này vẫn đúng khi hoàn tác nhiều thao tác đan xen:
Mọi thao tác sau thời điểm bỏ bài đều được hoàn tác **trước** thao tác bỏ bài đó (theo thứ tự LIFO). Khi hoàn tác hết các thao tác đứng sau, trạng thái của danh sách phát quay trở lại **chính xác** như ngay sau lúc bài bị bỏ, nên `position` đã ghi luôn khớp đúng vị trí cũ ban đầu.

## 4. Mã giả của undo

```text
HÀM undo():
    entry <- _pop_log()   // lấy và gỡ node đầu nhật ký trong O(1)
    NẾU entry LÀ None:
        TRẢ VỀ "Không còn thao tác nào để hoàn tác."
    NẾU entry.action == "add":
        // Gỡ bài cuối cùng khỏi danh sách phát
        NẾU size == 1:
            head <- None; tail <- None; size <- 0
        NGƯỢC LẠI:
            duyệt từ head tới node trước tail -> đặt next = None, cập nhật tail, size -= 1
        TRẢ VỀ "Đã hoàn tác thêm: " + entry.song_value
    NGƯỢC LẠI:   // entry.action == "remove"
        // Chèn lại entry.song_value vào đúng entry.position (tính từ 1)
        NẾU entry.position == 1:
            tạo new_node; new_node.next <- head; head <- new_node
            NẾU tail LÀ None: tail <- new_node
        NGƯỢC LẠI:
            đi entry.position - 2 bước từ head tới prev_node
            chèn new_node sau prev_node; nếu new_node.next là None thì tail <- new_node
        size <- size + 1
        TRẢ VỀ "Đã hoàn tác bỏ: " + entry.song_value + " (về vị trí " + entry.position + ")"
```

## 5. Big-O thời gian

| Việc | Big-O | Lý do |
|---|---|---|
| `add_song` | $O(n)$ | Phải duyệt từ `head` để kiểm tra mã trùng (`_find_code`); phần nối cuối `tail` và ghi nhật ký là $O(1)$. |
| `remove_song` | $O(n)$ | Duyệt từ `head` để tìm bài có mã `code` và vị trí `position`. |
| `undo` | $O(n)$ | Lấy thao tác từ nhật ký là $O(1)$, nhưng hoàn tác `"add"` (tìm node trước `tail` trên DSLK đơn) hoặc `"remove"` (đi tới `position - 2`) tốn $O(n)$ trong trường hợp xấu nhất. |
| `to_lines` | $O(n)$ | Duyệt qua toàn bộ $n$ node một lượt. |
| Ghi một thao tác vào nhật ký | $O(1)$ | Chèn trực tiếp vào đầu `_log_head` của danh sách liên kết đôi. |
| Lấy thao tác gần nhất | $O(1)$ | Gỡ trực tiếp node đầu `_log_head`. |
| Bỏ thao tác cũ nhất | $O(1)$ | Gỡ trực tiếp node cuối `_log_tail` nhờ con trỏ `prev`. |

## Nghiên cứu mở rộng

Stack là gì, push và pop, vì sao hoàn tác dùng stack; nhật ký của tôi khác stack thuần túy ở điểm:
- **Stack (ngăn xếp)** là cấu trúc dữ liệu hoạt động theo nguyên tắc **LIFO (Last-In, First-Out — vào sau, ra trước)** với hai thao tác chính ở cùng một đầu (đỉnh stack): **`push`** (đưa phần tử mới lên đỉnh) và **`pop`** (lấy và gỡ phần tử ở đỉnh ra).
- Nút **Hoàn tác (Undo)** luôn phải đảo ngược thao tác **mới nhất** trước rồi mới tới các thao tác cũ hơn, nên hoàn toàn khớp với mô hình LIFO của stack.
- **Điểm khác biệt của nhật ký trong bài so với stack thuần túy:** Stack thuần túy chỉ thao tác ở một đầu và không giới hạn số phần tử, còn nhật ký của bài có **giới hạn `limit`** nên khi đầy phải **cắt bỏ phần tử cũ nhất ở đáy (`_log_tail`)** — tức vừa `push`/`pop` ở đầu, vừa bỏ ở cuối (giống một bounded deque/stack).

Thiết kế nút "Làm lại": cấu trúc cần thêm, thay đổi trong `undo`, điều xảy ra khi có thao tác mới:
- **Cấu trúc cần thêm:** Thêm một ngăn xếp thứ hai là **`redo_log`** (cũng là danh sách liên kết, dùng `_LogNode`) để lưu các thao tác vừa được hoàn tác.
- **Thay đổi trong `undo()`:** Sau khi đảo ngược thao tác `entry` thành công, thay vì vứt bỏ `entry`, ta đẩy `entry` vào đỉnh của `redo_log`.
- **Điều xảy ra khi có thao tác mới (`add_song` hoặc `remove_song` thành công):** Toàn bộ `redo_log` phải bị **xóa sạch** (`redo_head = None`), vì lịch sử đã rẽ sang nhánh mới — giống cách hoạt động của Word, VS Code hay trình duyệt.

Mã giả của `redo`:

```text
HÀM redo():
    entry <- _pop_redo()
    NẾU entry LÀ None:
        TRẢ VỀ "Không còn thao tác nào để làm lại."
    NẾU entry.action == "add":
        // Thêm lại entry.song_value vào cuối danh sách phát và ghi vào undo_log
    NGƯỢC LẠI:   // entry.action == "remove"
        // Gỡ lại bài tại entry.position và ghi vào undo_log
    TRẢ VỀ thông báo đã làm lại
```

Một ứng dụng có hoàn tác và một thao tác không hoàn tác được:
- **Ứng dụng:** Trình soạn thảo văn bản (Microsoft Word / Google Docs) hoặc IDE (VS Code) hỗ trợ `Ctrl + Z` (Hoàn tác) rất tốt cho việc gõ/xóa chữ.
- **Thao tác không hoàn tác được:** **Lưu đè tệp và đóng ứng dụng**, hoặc **Gửi email** trong Gmail sau khi hết thời gian chờ "Undo Send" — vì dữ liệu đã ghi xuống đĩa cứng hoặc đã rời khỏi máy chủ sang hộp thư người nhận, không thể đảo ngược trạng thái bên ngoài.

Nguồn đã đọc:

1. Tài liệu Python & Cấu trúc dữ liệu — *Stack (LIFO) và Undo/Redo pattern*: https://docs.python.org/3/tutorial/datastructures.html#using-lists-as-stacks
2. Trao đổi với trợ lý AI để hệ thống hóa mô hình hai ngăn xếp Undo/Redo và cách xử lý nhánh mới khi xóa `redo_log`.
