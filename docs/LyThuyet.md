# TỔNG HỢP LÝ THUYẾT CẤU TRÚC DỮ LIỆU & GIẢI THUẬT ÁP DỤNG

Tài liệu này hệ thống hóa toàn bộ lý thuyết **Cấu trúc dữ liệu** và **Thuật toán** được tự cài đặt thủ công bằng ngôn ngữ Python 3 trong 3 module của hệ thống Quản lý Thư viện ([`book.py`](book.py), [`reader.py`](reader.py), [`library.py`](library.py)), tuân thủ nguyên tắc **không sử dụng** các cấu trúc/hàm dựng sẵn thay thế như `dict`, `set`, `heapq`, `collections.deque`, `sort()` hoặc `sorted()`.

| Thành phần DSA | Loại | Tệp cài đặt | Lớp / Hàm đại diện | Độ phức tạp chính |
| :--- | :---: | :--- | :--- | :---: |
| **Cây AVL** | CTDL | `book.py`, `reader.py` | `BookAVLTree`, `ReaderAVLTree` | Tìm/Thêm/Xóa: $O(\log n)$ |
| **Danh sách liên kết đơn** | CTDL | `reader.py` | `LoanLinkedList`, `LoanNode` | Thêm đầu: $O(1)$; Tìm/Xóa: $O(m)$ |
| **Hàng đợi FIFO** | CTDL | `book.py` | `ReservationQueue`, `QueueNode` | `enqueue`/`dequeue`: $O(1)$; `remove`: $O(q)$ |
| **Ngăn xếp LIFO** | CTDL | `library.py` | `UndoStack`, `ActionNode`, `UndoPayload` | `push`/`pop`: $O(1)$ |
| **Đống cực đại (Max-Heap)** | CTDL | `library.py` | `BookMaxHeap` | Dựng đống: $O(n)$; Top-$K$: $O(k \log n)$ |
| **Mảng tuần tự** | CTDL | `book.py`, `reader.py`, `library.py` | `list` thuần (bộ đệm) | Truy cập chỉ số: $O(1)$ |
| **Tái cân bằng AVL (LL/LR/RR/RL)** | Thuật toán | `book.py`, `reader.py` | `_rebalance`, `_rotate_left`, `_rotate_right` | $O(\log n)$ |
| **Duyệt trung thứ tự (In-order)** | Thuật toán | `book.py`, `reader.py` | `_inorder`, `inorder` | $\Theta(n)$ |
| **Tìm kiếm AVL & Tuyến tính** | Thuật toán | `book.py`, `reader.py` | `search`, `search_by_title`, `search_by_name` | Theo mã: $O(\log n)$; Theo tên: $\Theta(n)$ |
| **Sắp xếp trộn (Merge Sort)** | Thuật toán | `library.py` | `merge_sort_books`, `_merge` | $\Theta(n \log n)$ (ổn định) |
| **Vun đống Floyd & Top-$K$** | Thuật toán | `library.py` | `_build_heap`, `_sift_down`, `extract_top_k` | $O(n + k \log n)$ |

*(Quy ước ký hiệu: $n$ là số đầu sách hoặc độc giả; $m$ là số phiếu mượn của một độc giả; $q$ là số người trong hàng chờ; $u$ là số thao tác trong lịch sử Undo).*

---

## PHẦN 1: CẤU TRÚC DỮ LIỆU (DATA STRUCTURES)

### 1.1. Cây nhị phân tìm kiếm cân bằng AVL (`BookAVLTree`, `ReaderAVLTree`)
* **Lý thuyết:**
  * Là cây nhị phân tìm kiếm (BST) có cơ chế tự cân bằng chiều cao.
  * Tại mọi nút $v$, **hệ số cân bằng** $BF(v) = \text{height}(v.\text{left}) - \text{height}(v.\text{right})$ luôn thỏa mãn:
    $$BF(v) \in \{-1, 0, 1\}$$
  * Nhờ bất biến trên, chiều cao $h$ của cây gồm $n$ nút luôn bị chặn bởi $h \le 1.44 \log_2(n + 2) - 0.328$, đảm bảo cây không bao giờ suy biến thành đường thẳng.
* **Lý do lựa chọn:**
  * Nếu dùng **BST thường**, khi nạp mã sách/độc giả tăng dần (`B001`, `B002`, `B003`...) cây suy biến thành danh sách liên kết làm thời gian tìm kiếm tăng lên $O(n)$.
  * Nếu dùng **mảng đã sắp xếp**, tìm nhị phân mất $O(\log n)$ nhưng thêm/xóa phải dịch chuyển phần tử mất $O(n)$. Cây AVL giữ $O(\log n)$ cho cả tìm kiếm, thêm và xóa, đồng thời luôn duy trì thứ tự khóa tăng dần.
* **Cài đặt trong bài:**
  * Trong [`book.py`](book.py): [`BookAVLNode`](book.py#L155) lưu đối tượng `Book` cùng con trỏ `left`, `right`, `height = 1`; [`BookAVLTree`](book.py#L165) quản lý danh mục sách theo khóa chính `book_id`.
  * Trong [`reader.py`](reader.py): [`ReaderAVLNode`](reader.py#L192) và [`ReaderAVLTree`](reader.py#L202) quản lý hồ sơ bạn đọc theo khóa chính `reader_id`.
* **Độ phức tạp:**
  * Thời gian `insert`, `delete`, `search`, `contains`: $O(\log n)$ trong mọi trường hợp (tốt nhất, trung bình, xấu nhất).
  * Bộ nhớ: $O(n)$ để lưu $n$ nút trên cây.

### 1.2. Danh sách liên kết đơn (`LoanLinkedList`)
* **Lý thuyết:**
  * Cấu trúc dữ liệu tuyến tính gồm chuỗi các nút rời rạc trong bộ nhớ; mỗi nút chứa dữ liệu và con trỏ `next` trỏ tới nút kế tiếp (nút cuối trỏ về `None`).
  * Không yêu cầu cấp phát vùng nhớ liên tiếp như mảng tĩnh; hỗ trợ chèn hoặc xóa ở đầu danh sách trong thời gian hằng số $O(1)$.
* **Lý do lựa chọn:**
  * Lịch sử giao dịch của một độc giả tăng liên tục theo thời gian và một độc giả có thể mượn lặp lại cùng một mã sách ở nhiều thời điểm khác nhau (cho phép **trùng khóa `book_id`**).
  * Giao dịch mới nhất luôn cần đặt lên đầu danh sách để hiển thị ưu tiên; `add_first` thực hiện việc này trong $O(1)$.
* **Cài đặt trong bài:**
  * Trong [`reader.py`](reader.py): [`LoanRecord`](reader.py#L7) lưu chi tiết phiếu mượn (`book_id`, `book_title`, `borrow_date`, `due_date`, `return_date`); [`LoanNode`](reader.py#L53) gói bản ghi với con trỏ `next`; [`LoanLinkedList`](reader.py#L61) quản lý `head` và `size`.
  * Mỗi [`Reader`](reader.py#L153) sở hữu 2 danh sách liên kết độc lập: `active_loans` (tối đa `MAX_LOANS = 5` sách đang giữ) và `history` (toàn bộ lịch sử mượn/trả).
  * Các phương thức trọng tâm: [`add_first`](reader.py#L68) ($O(1)$), [`find_by_book_id`](reader.py#L75), [`find_active_by_book_id`](reader.py#L84), [`remove_by_book_id`](reader.py#L93) dùng 2 con trỏ `prev`/`curr` ($O(m)$), và [`clone`](reader.py#L134) dùng con trỏ `tail` sao chép sâu mà vẫn giữ nguyên thứ tự gốc.
* **Độ phức tạp:**
  * `add_first`, `is_empty`, `__len__`: $O(1)$.
  * `find_by_book_id`, `find_active_by_book_id`, `remove_by_book_id`, `contains`, `clone`: $O(m)$.
  * Bộ nhớ: $O(m)$ với $m$ là số phiếu mượn của độc giả.

### 1.3. Hàng đợi FIFO (`ReservationQueue`)
* **Lý thuyết:**
  * Cấu trúc tuyến tính tuân theo nguyên tắc **FIFO** (*First-In, First-Out* — Vào trước, Ra trước).
  * Cài đặt bằng danh sách liên kết với 2 con trỏ: `front` (đầu hàng đợi — nơi lấy phần tử ra) và `rear` (cuối hàng đợi — nơi thêm phần tử mới vào).
* **Lý do lựa chọn:**
  * Nghiệp vụ đặt trước sách yêu cầu tính công bằng: độc giả đăng ký sớm nhất khi sách hết bản khả dụng phải được ưu tiên nhận sách trước khi có người trả.
  * Dùng 2 con trỏ `front`/`rear` giúp cả `enqueue` và `dequeue` đạt $O(1)$, tránh chi phí dịch mảng $O(q)$ như khi dùng `list.pop(0)`.
* **Cài đặt trong bài:**
  * Trong [`book.py`](book.py): [`QueueNode`](book.py#L4) lưu `reader_id` và `next`; [`ReservationQueue`](book.py#L12) gắn trực tiếp vào thuộc tính `waitlist` của mỗi đối tượng [`Book`](book.py#L109).
  * Các phương thức: [`enqueue`](book.py#L20) ($O(1)$), [`dequeue`](book.py#L31) ($O(1)$, tự đặt lại `rear = None` khi hàng đợi rỗng), [`peek`](book.py#L42) ($O(1)$), [`contains`](book.py#L52) ($O(q)$), [`position`](book.py#L79) ($O(q)$), [`remove`](book.py#L61) hỗ trợ hủy đặt trước ở vị trí bất kỳ và cập nhật lại `rear` nếu xóa nút cuối ($O(q)$), cùng [`clone`](book.py#L99) phục vụ Undo.
* **Độ phức tạp:**
  * `enqueue`, `dequeue`, `peek`, `is_empty`, `__len__`: $O(1)$.
  * `contains`, `remove`, `position`, `to_list`, `clone`: $O(q)$.
  * Bộ nhớ: $O(q)$.

### 1.4. Ngăn xếp LIFO (`UndoStack`)
* **Lý thuyết:**
  * Cấu trúc tuyến tính hoạt động theo nguyên tắc **LIFO** (*Last-In, First-Out* — Vào sau, Ra trước).
  * Mọi thao tác thêm (`push`), lấy ra (`pop`) và xem đỉnh (`peek`) đều chỉ diễn ra tại một đầu duy nhất gọi là đỉnh ngăn xếp `top`.
* **Lý do lựa chọn:**
  * Cơ chế hoàn tác (Undo) luôn đảo ngược thao tác làm thay đổi dữ liệu gần nhất trước tiên, khớp hoàn toàn với mô hình LIFO.
* **Cài đặt trong bài:**
  * Trong [`library.py`](library.py): [`UndoPayload`](library.py#L24) đóng gói mã và bản sao trạng thái (`book_snap`, `reader_snap`, `loan_snap`, `dequeued_reader_snap`); [`ActionNode`](library.py#L46) lưu `action_type`, `payload`, `next`; [`UndoStack`](library.py#L55) quản lý con trỏ `top` và `size`.
  * Hỗ trợ 9 loại thao tác: `ADD_BOOK`, `UPDATE_BOOK`, `DELETE_BOOK`, `ADD_READER`, `DELETE_READER`, `BORROW`, `RETURN`, `RESERVE`, `CANCEL_RESERVE`.
  * Kết hợp với phương thức `.clone()` (**Deep Copy thủ công**) trên `Book`, `Reader`, `LoanRecord` để bản lưu trong ngăn xếp hoàn toàn tách biệt tham chiếu với dữ liệu đang vận hành trên cây AVL.
* **Độ phức tạp:**
  * `push`, `pop`, `peek`, `is_empty`, `__len__`, `clear`: $O(1)$.
  * Bộ nhớ: $O(u)$ (kèm kích thước snapshot của đối tượng được lưu).

### 1.5. Đống cực đại — Binary Max-Heap (`BookMaxHeap`)
* **Lý thuyết:**
  * Là cây nhị phân hoàn chỉnh biểu diễn gọn trên mảng tuần tự (0-indexed), trong đó nút tại chỉ số $i$ có:
    * Con trái tại chỉ số $2i + 1$, con phải tại chỉ số $2i + 2$.
    * Nút cha tại chỉ số $\lfloor (i - 1) / 2 \rfloor$.
  * Thỏa mãn tính chất Max-Heap: giá trị khóa tại nút cha luôn lớn hơn hoặc bằng các nút con ($\text{borrow\_count}[i] \ge \text{borrow\_count}[2i + 1]$ và $\text{borrow\_count}[2i + 2]$).
* **Lý do lựa chọn:**
  * Khi cần thống kê Top-$K$ sách được mượn nhiều nhất ($K \ll n$), việc dựng đống $O(n)$ và rút $K$ phần tử đỉnh $O(k \log n)$ nhanh hơn việc sắp xếp lại toàn bộ $n$ cuốn sách mất $O(n \log n)$.
* **Cài đặt trong bài:**
  * [`BookMaxHeap`](library.py#L93) trong [`library.py`](library.py): lưu mảng `data` sao chép thủ công từ danh sách sách, theo dõi `size`, khóa so sánh là `borrow_count`.
* **Độ phức tạp:**
  * Bộ nhớ: $O(n)$ cho mảng lưu con trỏ tới $n$ cuốn sách.

### 1.6. Mảng tuần tự (`list` thuần)
* **Lý thuyết:** Tập hợp phần tử lưu trữ liên tiếp theo chỉ số, hỗ trợ truy cập ngẫu nhiên theo chỉ số $O(1)$.
* **Vai trò trong bài:** Chỉ dùng làm bộ đệm tạm để thu thập danh sách từ cây AVL (`inorder()`), truyền dữ liệu đầu vào cho `merge_sort_books` và `BookMaxHeap`, hoặc tạm giữ các phiếu mượn khi đọc tệp trước khi nạp vào `LoanLinkedList`.

---

## PHẦN 2: THUẬT TOÁN ÁP DỤNG (ALGORITHMS)

### 2.1. Thuật toán thêm, xóa và tái cân bằng trên Cây AVL
* **Nguyên lý & Các bước thực hiện:**
  1. **Chèn (`_insert`) / Xóa (`_delete`):** Thực hiện theo quy tắc BST chuẩn. Khi xóa nút có đủ 2 con, tìm nút nhỏ nhất của cây con phải ([`_min_value_node`](book.py#L248)) làm nút thế mạng rồi đệ quy xóa nút thế mạng đó ở nhánh phải.
  2. **Cập nhật chiều cao (`_update_height`):** Trên đường đệ quy quay lui từ dưới lên, tính `height = 1 + max(height(left), height(right))`.
  3. **Tái cân bằng ([`_rebalance`](book.py#L208)):** Tính $BF = \text{height(left)} - \text{height(right)}$ và xử lý 4 trường hợp mất cân bằng:
     * **Left-Left (LL):** $BF > 1$ và $BF(\text{left}) \ge 0 \Rightarrow$ Xoay phải đơn (`_rotate_right`).
     * **Left-Right (LR):** $BF > 1$ và $BF(\text{left}) < 0 \Rightarrow$ Xoay trái con trái (`_rotate_left`), sau đó xoay phải nút hiện tại (`_rotate_right`).
     * **Right-Right (RR):** $BF < -1$ và $BF(\text{right}) \le 0 \Rightarrow$ Xoay trái đơn (`_rotate_left`).
     * **Right-Left (RL):** $BF < -1$ và $BF(\text{right}) > 0 \Rightarrow$ Xoay phải con phải (`_rotate_right`), sau đó xoay trái nút hiện tại (`_rotate_left`).
* **Cài đặt trong bài:** Được cài đặt đồng bộ ở [`BookAVLTree`](book.py#L165-L273) (`book.py`) và [`ReaderAVLTree`](reader.py#L202-L310) (`reader.py`). Phương thức công khai `insert` kiểm tra trùng mã trước để từ chối bản ghi trùng khóa.
* **Độ phức tạp:**
  * Thời gian: Tốt nhất / Trung bình / Xấu nhất đều là $O(\log n)$.
  * Bộ nhớ phụ: $O(\log n)$ cho ngăn xếp lời gọi đệ quy.

### 2.2. Thuật toán duyệt cây trung thứ tự (In-order Traversal)
* **Nguyên lý:** Duyệt đệ quy theo thứ tự **Trái $\rightarrow$ Gốc $\rightarrow$ Phải**. Nhờ tính chất BST ($key(\text{left}) < key(\text{root}) < key(\text{right})$), kết quả thu được tự động có thứ tự tăng dần theo khóa chính mà không cần gọi thuật toán sắp xếp.
* **Cài đặt trong bài:** [`_inorder`](book.py#L275) & [`inorder`](book.py#L322) trong `book.py`; [`_inorder`](reader.py#L312) & [`inorder`](reader.py#L359) trong `reader.py`. Được dùng khi xuất danh mục sách/độc giả, thống kê quá hạn, và lưu dữ liệu ra tệp theo thứ tự mã tăng dần.
* **Độ phức tạp:**
  * Thời gian: $\Theta(n)$ trong mọi trường hợp (đi qua mỗi nút đúng 1 lần).
  * Bộ nhớ phụ: $O(n)$ cho danh sách kết quả + $O(\log n)$ ngăn xếp đệ quy.

### 2.3. Thuật toán Tìm kiếm (AVL Search & Linear Search)
1. **Tìm kiếm nhị phân lặp trên cây AVL ([`search`](book.py#L300), [`search`](reader.py#L337)):**
   * **Nguyên lý (Chia để trị):** Bắt đầu từ `root`, dùng vòng lặp `while` so sánh khóa cần tìm với khóa tại nút hiện tại; nếu nhỏ hơn thì rẽ trái, lớn hơn thì rẽ phải, loại bỏ một nửa cây con ở mỗi bước.
   * **Độ phức tạp:** Thời gian tốt nhất $O(1)$ (khớp tại gốc), trung bình và xấu nhất $O(\log n)$; bộ nhớ phụ $O(1)$ (không tốn ngăn xếp đệ quy).
2. **Tìm kiếm tuần tự theo từ khóa ([`search_by_title`](book.py#L312), [`search_by_name`](reader.py#L349)):**
   * **Nguyên lý:** Gọi `inorder()` lấy toàn bộ phần tử trên cây, sau đó duyệt tuần tự từng phần tử để kiểm tra chuỗi con không phân biệt chữ hoa/thường (`keyword.lower() in field.lower()`).
   * **Độ phức tạp:** Thời gian $\Theta(n)$; bộ nhớ phụ $O(n)$.

### 2.4. Thuật toán Sắp xếp trộn ổn định — Merge Sort
* **Nguyên lý (Chia để trị — Divide and Conquer):**
  1. **Chia (Divide):** Nếu mảng có độ dài $n \le 1$, trả về bản sao mảng. Ngược lại, chia đôi tại `mid = n // 2` thành hai mảng con `left` và `right`.
  2. **Trị (Conquer):** Gọi đệ quy `merge_sort_books` sắp xếp từng nửa.
  3. **Trộn (Merge):** Dùng 2 con trỏ `i`, `j` quét song song hai mảng đã sắp xếp để gộp thành mảng mới dựa trên hàm trích xuất khóa `key_func` và cờ `reverse`.
* **Tính ổn định (Stability):** Trong hàm [`_merge`](library.py#L157), khi hai phần tử bằng khóa nhau:
  * Sắp xếp tăng dần dùng `l_key <= r_key` $\rightarrow$ ưu tiên lấy phần tử bên trái trước.
  * Sắp xếp giảm dần dùng `l_key >= r_key` $\rightarrow$ ưu tiên lấy phần tử bên trái trước.
  * Nhờ vậy, nếu đầu vào lấy từ `inorder()` (đã sắp tăng dần theo `book_id`), các cuốn sách trùng năm xuất bản hoặc trùng lượt mượn vẫn giữ nguyên thứ tự mã sách tăng dần.
* **Cài đặt trong bài:** [`_merge`](library.py#L157) và [`merge_sort_books`](library.py#L187), được [`LibraryManager.list_books`](library.py#L352) gọi để sắp xếp theo `id`, `title`, `year`, hoặc `borrow_count`.
* **Độ phức tạp:**
  * Thời gian: Tốt nhất / Trung bình / Xấu nhất đều là $\Theta(n \log n)$.
  * Bộ nhớ phụ: $O(n)$ cho các mảng tạm khi chia và trộn (cộng $O(\log n)$ ngăn xếp đệ quy).

### 2.5. Thuật toán Vun đống Floyd & Trích xuất Top-$K$
* **Nguyên lý:**
  1. **Vun đống từ dưới lên (Thuật toán Floyd — [`_build_heap`](library.py#L127)):** Các phần tử từ chỉ số $\lfloor n/2 \rfloor$ đến $n - 1$ đều là nút lá (tự thỏa mãn tính chất đống). Thuật toán chỉ duyệt ngược từ chỉ số $\lfloor n/2 \rfloor - 1$ về `0` và gọi [`_sift_down`](library.py#L103) tại mỗi nút trong để đẩy phần tử nhỏ hơn xuống dưới, đảm bảo nút lớn nhất nổi lên đỉnh `data[0]`.
  2. **Rút Top-$K$ ([`extract_max`](library.py#L132) & [`extract_top_k`](library.py#L143)):** Lặp tối đa $K$ lần: lấy phần tử đỉnh `data[0]`, đưa phần tử cuối mảng `data[size - 1]` lên thay vào vị trí `0`, giảm `size` đi 1 và gọi `_sift_down(0)` để khôi phục tính chất Max-Heap.
* **Cài đặt trong bài:** Lớp [`BookMaxHeap`](library.py#L93) được gọi qua [`LibraryManager.top_k_borrowed`](library.py#L597).
* **Độ phức tạp:**
  * Dựng đống Floyd: $O(n)$ (chặt hơn $O(n \log n)$ nếu chèn từng phần tử từ trên xuống).
  * Rút $K$ phần tử: $O(k \log n)$.
  * Tổng thời gian: $O(n + k \log n)$; Bộ nhớ phụ: $O(n)$.

### 2.6. Các thuật toán nghiệp vụ & khôi phục trạng thái
1. **Luồng Mượn / Trả / Đặt trước ([`borrow_book`](library.py#L419), [`return_book`](library.py#L472), [`reserve_book`](library.py#L550)):**
   * Tra cứu đồng thời `Reader` và `Book` trên 2 cây AVL ($O(\log n_B + \log n_R)$), kiểm tra điều kiện biên (chưa giữ sách đó, số sách đang mượn $< 5$, còn bản khả dụng).
   * Khi trả sách: gỡ phiếu ở `active_loans` ($O(m)$), cập nhật `return_date` trong `history`, tính ngày trễ hạn; nếu `book.waitlist` không rỗng thì `dequeue()` lấy độc giả hợp lệ đứng đầu hàng đợi và tự động cấp sách cho người đó.
2. **Hoàn tác bằng Snapshot ([`undo_last_action`](library.py#L614)):**
   * Trước khi sửa dữ liệu, lưu bản sao `.clone()` vào `UndoStack`. Khi Undo, `pop()` trong $O(1)$ và thực thi thao tác nghịch đảo (`delete` đối với thêm mới, hoặc `_replace_book` / `_replace_reader` đối với cập nhật/xóa/mượn/trả).
3. **Khôi phục thứ tự DSLK khi đọc tệp ([`_flush_reader_loans`](library.py#L682)):**
   * Tệp lưu phiếu mượn theo thứ tự từ `head` (mới nhất) đến cuối (cũ nhất). Khi đọc vào mảng tạm, thuật toán **duyệt ngược từ cuối mảng về đầu** (`range(len(pending) - 1, -1, -1)`) rồi gọi `add_first()` để giữ nguyên chính xác thứ tự thời gian ban đầu trong $O(m)$.

---

## PHẦN 3: TÓM TẮT CÁC ĐIỂM SO SÁNH CỐT LÕI KHI BẢO VỆ

* **Tại sao dùng Cây AVL thay vì `dict` hay BST thường?** `dict` tra cứu $O(1)$ nhưng không giữ thứ tự khóa (muốn liệt kê theo mã tăng dần tốn thêm $O(n \log n)$); BST thường suy biến $O(n)$ khi dữ liệu tăng dần; Cây AVL giữ $O(\log n)$ ổn định cho mọi thao tác và cho phép duyệt `inorder()` ra ngay danh sách có thứ tự trong $\Theta(n)$.
* **Tại sao xóa nút AVL phải kiểm tra cân bằng ngược lên tận gốc, còn chèn chỉ xoay tối đa 1 lần?** Sau khi chèn làm mất cân bằng tại tổ tiên gần nhất, 1 phép xoay đơn/kép đưa chiều cao cây con về đúng giá trị cũ nên các nút phía trên không bị ảnh hưởng. Ngược lại, sau khi xóa, phép xoay có thể làm chiều cao cây con giảm đi 1, gây mất cân bằng dây chuyền lên các tổ tiên phía trên.
* **Tại sao lịch sử mượn trả dùng Danh sách liên kết đơn mà không dùng Cây AVL?** Vì một độc giả có thể mượn lặp lại cùng một `book_id` nhiều lần (trùng khóa) và luôn ưu tiên xem giao dịch mới nhất ở đầu danh sách (`add_first` trong $O(1)$).
* **Tại sao dùng Merge Sort thay vì Quick Sort?** Quick Sort có trường hợp xấu nhất $O(n^2)$ và không ổn định (Unstable); Merge Sort đảm bảo $\Theta(n \log n)$ trong mọi trường hợp và giữ nguyên thứ tự tương đối khi các sách có cùng tiêu chí phụ (cùng năm xuất bản hoặc lượt mượn).
