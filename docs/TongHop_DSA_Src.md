# TỔNG HỢP LÝ THUYẾT DSA ÁP DỤNG TRONG 3 FILE LOGIC (`src/`)

Tài liệu này tổng hợp và ánh xạ trực tiếp lý thuyết trong [`docs/LyThuyet.md`](LyThuyet.md) vào 3 tệp mã nguồn Python nằm trong thư mục `src/`: [`src/book.py`](../src/book.py), [`src/reader.py`](../src/reader.py) và [`src/library.py`](../src/library.py).

Toàn bộ hệ thống tự cài đặt thủ công các cấu trúc dữ liệu và thuật toán bằng Python 3 thuần, **không sử dụng** `dict`, `set`, `heapq`, `collections.deque`, `sort()` hay `sorted()`.

---

## 1. Bảng ánh xạ tổng quan

| Tệp nguồn | Vai trò | Cấu trúc dữ liệu áp dụng | Thuật toán áp dụng | Mục tham chiếu (`LyThuyet.md`) |
| :--- | :--- | :--- | :--- | :--- |
| [`src/book.py`](../src/book.py) | Quản lý Sách & Hàng chờ đặt trước | Cây AVL (`BookAVLTree`), Hàng đợi FIFO (`ReservationQueue`), Deep Copy (`clone`) | Tái cân bằng AVL (LL/LR/RR/RL), duyệt In-order, Tìm kiếm nhị phân lặp, Tìm kiếm tuyến tính theo tên | Mục 1.1, 1.3, 1.4, 2.1, 2.2, 2.3 |
| [`src/reader.py`](../src/reader.py) | Quản lý Độc giả & Lịch sử mượn/trả | Cây AVL (`ReaderAVLTree`), Danh sách liên kết đơn (`LoanLinkedList`), Deep Copy (`clone`) | Tái cân bằng AVL, Kỹ thuật 2 con trỏ (`prev`/`curr`), duyệt In-order, Tìm kiếm nhị phân lặp, Tìm kiếm tuyến tính theo họ tên | Mục 1.1, 1.2, 1.4, 2.1, 2.2, 2.3 |
| [`src/library.py`](../src/library.py) | Tầng nghiệp vụ điều phối, Thống kê & Undo | Ngăn xếp LIFO (`UndoStack`), Đống cực đại (`BookMaxHeap`), Mảng tuần tự (`list` thuần) | Merge Sort ổn định, Vun đống Floyd & trích xuất Top-$K$, Điều phối Mượn/Trả/Đặt trước, Undo bằng Snapshot, Duyệt ngược khôi phục DSLK khi đọc tệp | Mục 1.4, 1.5, 1.6, 2.4, 2.5, 2.6 |

---

## 2. Chi tiết theo từng tệp logic trong `src/`

### 2.1. [`src/book.py`](../src/book.py) — Quản lý Sách & Hàng chờ đặt trước

#### Cấu trúc dữ liệu áp dụng
- **Cây AVL (`BookAVLNode`, `BookAVLTree`)** — *Mục 1.1*:
  - [`BookAVLNode`](../src/book.py#L155): lưu đối tượng `Book`, hai con trỏ `left`/`right`, và `height = 1`.
  - [`BookAVLTree`](../src/book.py#L165): quản lý danh mục đầu sách theo khóa chính `book_id`, luôn duy trì hệ số cân bằng $BF = \text{height(left)} - \text{height(right)} \in \{-1, 0, 1\}$.
- **Hàng đợi FIFO bằng danh sách liên kết 2 con trỏ (`QueueNode`, `ReservationQueue`)** — *Mục 1.3*:
  - [`QueueNode`](../src/book.py#L4): lưu `reader_id` và `next`.
  - [`ReservationQueue`](../src/book.py#L12): dùng 2 con trỏ `front` (đầu) và `rear` (cuối), gắn trực tiếp vào thuộc tính `Book.waitlist` để đảm bảo thứ tự đặt trước công bằng FIFO.
- **Bản sao độc lập / Deep Copy thủ công** — *Mục 1.4*:
  - `ReservationQueue.clone()` và `Book.clone()` tạo bản sao tách biệt tham chiếu phục vụ Undo.

#### Thuật toán áp dụng
- **Thêm, xóa & tái cân bằng AVL 4 trường hợp LL/LR/RR/RL** — *Mục 2.1*:
  - [`_rebalance`](../src/book.py#L208), `_rotate_right`, `_rotate_left`, `_insert`, `_min_value_node`, `_delete` — thời gian $O(\log n)$, bộ nhớ phụ đệ quy $O(\log n)$.
- **Duyệt trung thứ tự (In-order Traversal)** — *Mục 2.2*:
  - [`_inorder`](../src/book.py#L275) và `inorder()` duyệt *Trái → Gốc → Phải* để xuất danh sách tăng dần theo `book_id` trong $\Theta(n)$.
- **Tìm kiếm nhị phân lặp & tìm kiếm tuyến tính** — *Mục 2.3*:
  - [`search`](../src/book.py#L300): dùng vòng lặp `while` đạt $O(\log n)$, bộ nhớ phụ $O(1)$.
  - [`search_by_title`](../src/book.py#L312): duyệt `inorder()` rồi so khớp chuỗi con không phân biệt hoa/thường trong $\Theta(n)$.

#### Bảng độ phức tạp các thao tác chính

| Lớp | Phương thức chính | Độ phức tạp thời gian | Ghi chú |
| :--- | :--- | :---: | :--- |
| `ReservationQueue` | `enqueue`, `dequeue`, `peek` | $O(1)$ | Tự đặt lại `rear = None` khi rỗng |
| `ReservationQueue` | `contains`, `remove`, `position`, `clone` | $O(q)$ | `remove` cập nhật lại `rear` nếu xóa cuối |
| `BookAVLTree` | `insert`, `delete`, `search`, `contains` | $O(\log n)$ | Chèn từ chối trùng `book_id` |
| `BookAVLTree` | `inorder`, `search_by_title` | $\Theta(n)$ | `inorder` trả về thứ tự tăng dần |

---

### 2.2. [`src/reader.py`](../src/reader.py) — Quản lý Độc giả & Lịch sử mượn/trả

#### Cấu trúc dữ liệu áp dụng
- **Cây AVL (`ReaderAVLNode`, `ReaderAVLTree`)** — *Mục 1.1*:
  - [`ReaderAVLNode`](../src/reader.py#L192) và [`ReaderAVLTree`](../src/reader.py#L202) quản lý hồ sơ bạn đọc theo khóa chính `reader_id`.
- **Danh sách liên kết đơn (`LoanRecord`, `LoanNode`, `LoanLinkedList`)** — *Mục 1.2*:
  - [`LoanRecord`](../src/reader.py#L7): lưu `book_id`, `book_title`, `borrow_date`, `due_date`, `return_date` kèm `is_returned()` và `days_overdue()`.
  - [`LoanNode`](../src/reader.py#L53) & [`LoanLinkedList`](../src/reader.py#L61): dùng cho `Reader.active_loans` (giới hạn `MAX_LOANS = 5`) và `Reader.history` (cho phép trùng `book_id` ở nhiều lần mượn khác nhau).
- **Deep Copy thủ công** — *Mục 1.4*:
  - `LoanRecord.clone()`, `LoanLinkedList.clone()` (dùng con trỏ `tail` để bảo toàn thứ tự `head → cuối`) và `Reader.clone()`.

#### Thuật toán áp dụng
- **Thêm, xóa & tái cân bằng AVL** — *Mục 2.1*:
  - [`_rebalance`](../src/reader.py#L245), `_rotate_right`, `_rotate_left`, `_insert`, `_min_value_node`, `_delete` — $O(\log n)$.
- **Kỹ thuật 2 con trỏ `prev`/`curr` trên DSLK đơn** — *Mục 1.2*:
  - [`remove_by_book_id`](../src/reader.py#L93) gỡ phiếu mượn khỏi `active_loans` trong $O(m)$.
- **Duyệt In-order & Tìm kiếm AVL / Tuyến tính theo họ tên** — *Mục 2.2, 2.3*:
  - [`search`](../src/reader.py#L337) ($O(\log n)$, bộ nhớ phụ $O(1)$) và [`search_by_name`](../src/reader.py#L349) ($\Theta(n)$).

#### Bảng độ phức tạp các thao tác chính

| Lớp | Phương thức chính | Độ phức tạp thời gian | Ghi chú |
| :--- | :--- | :---: | :--- |
| `LoanLinkedList` | `add_first`, `is_empty`, `__len__` | $O(1)$ | Giao dịch mới nhất nằm ở đầu danh sách |
| `LoanLinkedList` | `find_by_book_id`, `find_active_by_book_id`, `remove_by_book_id`, `clone` | $O(m)$ | `clone` giữ nguyên thứ tự gốc bằng `tail` |
| `ReaderAVLTree` | `insert`, `delete`, `search`, `contains` | $O(\log n)$ | Chèn từ chối trùng `reader_id` |
| `ReaderAVLTree` | `inorder`, `search_by_name` | $\Theta(n)$ | Duyệt *Trái → Gốc → Phải* |

---

### 2.3. [`src/library.py`](../src/library.py) — Tầng điều phối nghiệp vụ, Thống kê & Undo

#### Cấu trúc dữ liệu áp dụng
- **Ngăn xếp LIFO (`UndoPayload`, `ActionNode`, `UndoStack`)** — *Mục 1.4*:
  - [`UndoPayload`](../src/library.py#L24), [`ActionNode`](../src/library.py#L46), [`UndoStack`](../src/library.py#L55) (`push`/`pop` trong $O(1)$).
  - Lưu snapshot `.clone()` trước khi thay đổi dữ liệu cho 9 loại thao tác: `ADD_BOOK`, `UPDATE_BOOK`, `DELETE_BOOK`, `ADD_READER`, `DELETE_READER`, `BORROW`, `RETURN`, `RESERVE`, `CANCEL_RESERVE`.
- **Đống cực đại — Binary Max-Heap (`BookMaxHeap`)** — *Mục 1.5*:
  - [`BookMaxHeap`](../src/library.py#L93): biểu diễn cây nhị phân hoàn chỉnh trên mảng tuần tự (con trái `2i + 1`, con phải `2i + 2`), khóa so sánh là `borrow_count`.
- **Mảng tuần tự (`list` thuần)** — *Mục 1.6*:
  - Dùng làm bộ đệm trung gian khi lấy dữ liệu từ `inorder()` để sắp xếp, dựng đống hoặc tạm giữ danh sách phiếu mượn khi đọc tệp.

#### Thuật toán áp dụng
- **Sắp xếp trộn ổn định — Merge Sort** — *Mục 2.4*:
  - [`_merge`](../src/library.py#L157) và [`merge_sort_books`](../src/library.py#L187): chia để trị, đạt $\Theta(n \log n)$ trong mọi trường hợp, bộ nhớ phụ $O(n)$.
  - Giữ tính ổn định nhờ điều kiện `l_key <= r_key` (tăng dần) / `l_key >= r_key` (giảm dần), được gọi trong [`list_books`](../src/library.py#L352) để sắp xếp theo `id`, `title`, `year`, `borrow_count`.
- **Vun đống Floyd & trích xuất Top-$K$** — *Mục 2.5*:
  - [`_build_heap`](../src/library.py#L127) duyệt ngược từ `size // 2 - 1` về `0` ($O(n)$), kết hợp [`_sift_down`](../src/library.py#L103) và [`extract_top_k`](../src/library.py#L143) ($O(k \log n)$) — tổng $O(n + k \log n)$.
- **Thuật toán điều phối lưu thông, Undo & khôi phục DSLK khi đọc tệp** — *Mục 2.6*:
  - [`borrow_book`](../src/library.py#L419), [`return_book`](../src/library.py#L472), [`reserve_book`](../src/library.py#L550), [`cancel_reservation`](../src/library.py#L578): tra cứu trên 2 cây AVL ($O(\log n_B + \log n_R)$), kiểm tra ràng buộc biên; khi trả sách tự động `dequeue()` chuyển cho độc giả hợp lệ đứng đầu hàng đợi.
  - [`undo_last_action`](../src/library.py#L614): `pop()` trong $O(1)$ và khôi phục trạng thái nghịch đảo bằng `_replace_book` / `_replace_reader` (bao gồm cả `dequeued_reader_snap` nếu thao tác trả sách có tự động chuyển hàng đợi).
  - [`_flush_reader_loans`](../src/library.py#L682): duyệt ngược mảng tạm từ cuối về đầu trước khi gọi `add_first()` để bảo toàn thứ tự thời gian của `active_loans` và `history` khi nạp từ tệp.

---

## 3. Sơ đồ phối hợp giữa 3 module

```text
+-------------------------------------------------------------------+
|                   src/library.py (LibraryManager)                 |
|  - UndoStack (LIFO + Snapshot)                                    |
|  - BookMaxHeap (Top-K borrow_count, Floyd O(n) + k log n)         |
|  - merge_sort_books (Stable Merge Sort, Theta(n log n))           |
|  - Điều phối Mượn/Trả/Đặt trước & Lưu/Đọc tệp                     |
+-----------------------+---------------------------+---------------+
                        |                           |
                        v                           v
+-------------------------------+   +-------------------------------+
|       src/book.py             |   |       src/reader.py           |
| - BookAVLTree (AVL theo ID)   |   | - ReaderAVLTree (AVL theo ID) |
| - ReservationQueue (FIFO)     |   | - LoanLinkedList (DSLK đơn)   |
| - Book.clone()                |   | - Reader.clone()              |
+-------------------------------+   +-------------------------------+
```

---

## 4. Kết quả đối chiếu & Lưu ý đường dẫn

### Độ khớp lý thuyết
- Cả 3 tệp trong `src/` **khớp đầy đủ** với thiết kế và phân tích lý thuyết tại [`docs/LyThuyet.md`](LyThuyet.md) về tên lớp, phương thức, bất biến CTDL, độ phức tạp thời gian/bộ nhớ, cũng như quy tắc không dùng CTDL dựng sẵn bị cấm.

### 2 lỗi đường dẫn cần chú ý (do di chuyển tệp vào `src/` và `docs/`)
1. **[`src/library.py`](../src/library.py#L6-L7):** Dòng 6 dùng `from book import Book, BookAVLTree`, còn dòng 7 đang là `from Lib_Manage.src.reader import LoanRecord, Reader, ReaderAVLTree`. Khi chạy trực tiếp `python3 src/library.py` sẽ dễ phát sinh `ModuleNotFoundError`; nên đồng bộ thành `from reader import LoanRecord, Reader, ReaderAVLTree`.
2. **[`docs/LyThuyet.md`](LyThuyet.md):** Các liên kết tương đối bên trong vẫn trỏ tới `book.py`, `reader.py`, `library.py` thay vì `../src/book.py`, `../src/reader.py`, `../src/library.py`.
