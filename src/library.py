from __future__ import annotations

from datetime import date, timedelta
from typing import Callable

from book import Book, BookAVLTree
from Lib_Manage.src.reader import LoanRecord, Reader, ReaderAVLTree

LOAN_DAYS: int = 14
DATA_FILE: str = "library_data.txt"

# Các loại thao tác hỗ trợ hoàn tác (Undo)
ADD_BOOK: str = "ADD_BOOK"
UPDATE_BOOK: str = "UPDATE_BOOK"
DELETE_BOOK: str = "DELETE_BOOK"
ADD_READER: str = "ADD_READER"
DELETE_READER: str = "DELETE_READER"
BORROW: str = "BORROW"
RETURN: str = "RETURN"
RESERVE: str = "RESERVE"
CANCEL_RESERVE: str = "CANCEL_RESERVE"


class UndoPayload:
    """Dữ liệu sao lưu trạng thái trước khi thực hiện thao tác để phục vụ Undo."""

    def __init__(
        self,
        book_id: str | None = None,
        reader_id: str | None = None,
        book_snap: Book | None = None,
        reader_snap: Reader | None = None,
        loan_snap: LoanRecord | None = None,
        dequeued_reader_id: str | None = None,
        dequeued_reader_snap: Reader | None = None,
    ) -> None:
        self.book_id: str | None = book_id
        self.reader_id: str | None = reader_id
        self.book_snap: Book | None = book_snap
        self.reader_snap: Reader | None = reader_snap
        self.loan_snap: LoanRecord | None = loan_snap
        self.dequeued_reader_id: str | None = dequeued_reader_id
        self.dequeued_reader_snap: Reader | None = dequeued_reader_snap


class ActionNode:
    """Nút trong ngăn xếp lịch sử thao tác."""

    def __init__(self, action_type: str, payload: UndoPayload) -> None:
        self.action_type: str = action_type
        self.payload: UndoPayload = payload
        self.next: ActionNode | None = None


class UndoStack:
    """Ngăn xếp LIFO lưu lịch sử các thao tác thay đổi dữ liệu."""

    def __init__(self) -> None:
        self.top: ActionNode | None = None
        self.size: int = 0

    def push(self, action_type: str, payload: UndoPayload) -> None:
        """Đẩy một thao tác mới lên đỉnh ngăn xếp trong O(1)."""
        node = ActionNode(action_type, payload)
        node.next = self.top
        self.top = node
        self.size += 1

    def pop(self) -> ActionNode | None:
        """Lấy và xóa thao tác gần nhất khỏi đỉnh ngăn xếp trong O(1)."""
        if self.top is None:
            return None
        removed = self.top
        self.top = self.top.next
        self.size -= 1
        return removed

    def peek(self) -> ActionNode | None:
        """Xem thao tác ở đỉnh ngăn xếp mà không xóa."""
        return self.top

    def is_empty(self) -> bool:
        return self.size == 0

    def __len__(self) -> int:
        return self.size

    def clear(self) -> None:
        self.top = None
        self.size = 0


class BookMaxHeap:
    """Đống cực đại (Max-Heap) theo lượt mượn để trích xuất Top-K sách nổi bật."""

    def __init__(self, books: list[Book]) -> None:
        self.data: list[Book] = []
        for book in books:
            self.data.append(book)
        self.size: int = len(self.data)
        self._build_heap()

    def _sift_down(self, idx: int) -> None:
        """Vun đống xuống tại chỉ số idx theo borrow_count trong O(log n)."""
        while True:
            largest = idx
            left = 2 * idx + 1
            right = 2 * idx + 2

            if (
                left < self.size
                and self.data[left].borrow_count > self.data[largest].borrow_count
            ):
                largest = left
            if (
                right < self.size
                and self.data[right].borrow_count > self.data[largest].borrow_count
            ):
                largest = right

            if largest == idx:
                break

            self.data[idx], self.data[largest] = self.data[largest], self.data[idx]
            idx = largest

    def _build_heap(self) -> None:
        """Xây dựng đống cực đại từ dưới lên (thuật toán Floyd) trong O(n)."""
        for i in range(self.size // 2 - 1, -1, -1):
            self._sift_down(i)

    def extract_max(self) -> Book | None:
        """Rút cuốn sách có borrow_count lớn nhất khỏi đống trong O(log n)."""
        if self.size == 0:
            return None
        top_book = self.data[0]
        self.size -= 1
        if self.size > 0:
            self.data[0] = self.data[self.size]
            self._sift_down(0)
        return top_book

    def extract_top_k(self, k: int) -> list[Book]:
        """Trích xuất tối đa k cuốn sách được mượn nhiều nhất trong O(k log n)."""
        if k <= 0:
            return []
        result: list[Book] = []
        count = k if k < self.size else self.size
        for _ in range(count):
            item = self.extract_max()
            if item is None:
                break
            result.append(item)
        return result


def _merge(
    left: list[Book],
    right: list[Book],
    key_func: Callable[[Book], object],
    reverse: bool,
) -> list[Book]:
    """Trộn hai mảng sách đã sắp xếp, bảo toàn tính ổn định (Stable)."""
    merged: list[Book] = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        l_key = key_func(left[i])
        r_key = key_func(right[j])
        take_left = (l_key >= r_key) if reverse else (l_key <= r_key)
        if take_left:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    while i < len(left):
        merged.append(left[i])
        i += 1
    while j < len(right):
        merged.append(right[j])
        j += 1
    return merged


def merge_sort_books(
    arr: list[Book],
    key_func: Callable[[Book], object],
    reverse: bool = False,
) -> list[Book]:
    """Sắp xếp trộn (Merge Sort) danh sách sách trong Theta(n log n), ổn định."""
    n = len(arr)
    if n <= 1:
        copy: list[Book] = []
        for item in arr:
            copy.append(item)
        return copy

    mid = n // 2
    left = merge_sort_books(arr[:mid], key_func, reverse)
    right = merge_sort_books(arr[mid:], key_func, reverse)
    return _merge(left, right, key_func, reverse)


class LibraryManager:
    """Bộ điều phối trung tâm các nghiệp vụ thư viện."""

    def __init__(self) -> None:
        self.books: BookAVLTree = BookAVLTree()
        self.readers: ReaderAVLTree = ReaderAVLTree()
        self.undo_stack: UndoStack = UndoStack()

    # --- Hàm tiện ích nội bộ ---
    @staticmethod
    def _norm(code: str) -> str:
        return code.strip().upper()

    @staticmethod
    def _has_delimiter(*fields: str) -> bool:
        for field in fields:
            if "|" in field:
                return True
        return False

    @staticmethod
    def _parse_date(date_str: str | None) -> date:
        if date_str is None or date_str.strip() == "":
            return date.today()
        return date.fromisoformat(date_str.strip())

    def _replace_book(self, snap: Book) -> None:
        self.books.delete(snap.book_id)
        self.books.insert(snap)

    def _replace_reader(self, snap: Reader) -> None:
        self.readers.delete(snap.reader_id)
        self.readers.insert(snap)

    @staticmethod
    def _lend(reader: Reader, book: Book, borrow_dt: date) -> LoanRecord:
        book.available_copies -= 1
        book.borrow_count += 1
        due_dt = borrow_dt + timedelta(days=LOAN_DAYS)
        record = LoanRecord(
            book_id=book.book_id,
            book_title=book.title,
            borrow_date=borrow_dt.isoformat(),
            due_date=due_dt.isoformat(),
        )
        reader.active_loans.add_first(record)
        reader.history.add_first(record.clone())
        return record

    # --- Nghiệp vụ Quản lý sách ---
    def add_book(
        self,
        book_id: str,
        title: str,
        author: str,
        year: int,
        total_copies: int,
    ) -> tuple[bool, str]:
        bid = self._norm(book_id)
        clean_title = title.strip()
        clean_author = author.strip()

        if not bid or not clean_title:
            return False, "Mã sách và tên sách không được để trống."
        if self._has_delimiter(bid, clean_title, clean_author):
            return False, "Thông tin sách không được chứa ký tự '|'."
        if total_copies < 1:
            return False, "Tổng số bản sao phải lớn hơn hoặc bằng 1."
        if self.books.contains(bid):
            return False, f"Mã sách {bid} đã tồn tại."

        new_book = Book(bid, clean_title, clean_author, year, total_copies)
        self.books.insert(new_book)
        self.undo_stack.push(ADD_BOOK, UndoPayload(book_id=bid))
        return True, f"Đã thêm sách [{bid}] {clean_title}."

    def update_book(
        self,
        book_id: str,
        title: str | None = None,
        author: str | None = None,
        year: int | None = None,
        total_copies: int | None = None,
    ) -> tuple[bool, str]:
        bid = self._norm(book_id)
        book = self.books.search(bid)
        if book is None:
            return False, f"Không tìm thấy sách có mã {bid}."

        new_title = book.title if title is None else title.strip()
        new_author = book.author if author is None else author.strip()
        new_year = book.year if year is None else year

        if not new_title:
            return False, "Tên sách không được để trống."
        if self._has_delimiter(new_title, new_author):
            return False, "Thông tin sách không được chứa ký tự '|'."

        borrowed = book.total_copies - book.available_copies
        if total_copies is not None:
            if total_copies < 1 or total_copies < borrowed:
                return (
                    False,
                    f"Tổng số bản sao mới phải >= {max(1, borrowed)} (đang cho mượn {borrowed} bản).",
                )
            new_total = total_copies
            new_available = total_copies - borrowed
        else:
            new_total = book.total_copies
            new_available = book.available_copies

        snap = book.clone()
        book.title = new_title
        book.author = new_author
        book.year = new_year
        book.total_copies = new_total
        book.available_copies = new_available

        self.undo_stack.push(
            UPDATE_BOOK, UndoPayload(book_id=bid, book_snap=snap)
        )
        return True, f"Đã cập nhật thông tin sách [{bid}]."

    def delete_book(self, book_id: str) -> tuple[bool, str]:
        bid = self._norm(book_id)
        book = self.books.search(bid)
        if book is None:
            return False, f"Không tìm thấy sách có mã {bid}."
        if book.available_copies < book.total_copies:
            return False, f"Không thể xóa sách {bid} vì đang có người mượn."
        if not book.waitlist.is_empty():
            return False, f"Không thể xóa sách {bid} vì đang có người đặt trước."

        snap = book.clone()
        self.books.delete(bid)
        self.undo_stack.push(
            DELETE_BOOK, UndoPayload(book_id=bid, book_snap=snap)
        )
        return True, f"Đã xóa sách [{bid}] {snap.title}."

    def find_book(self, book_id: str) -> Book | None:
        return self.books.search(self._norm(book_id))

    def search_books_by_title(self, keyword: str) -> list[Book]:
        return self.books.search_by_title(keyword.strip())

    def list_books(
        self, sort_by: str = "id", descending: bool = False
    ) -> list[Book]:
        all_books = self.books.inorder()
        criterion = sort_by.strip().lower()

        if criterion == "title":
            key_func: Callable[[Book], object] = lambda b: b.title.lower()
        elif criterion == "year":
            key_func = lambda b: b.year
        elif criterion == "borrow_count":
            key_func = lambda b: b.borrow_count
        else:
            key_func = lambda b: b.book_id

        return merge_sort_books(all_books, key_func, reverse=descending)

    # --- Nghiệp vụ Quản lý độc giả ---
    def add_reader(
        self, reader_id: str, full_name: str, phone: str
    ) -> tuple[bool, str]:
        rid = self._norm(reader_id)
        clean_name = full_name.strip()
        clean_phone = phone.strip()

        if not rid or not clean_name:
            return False, "Mã độc giả và họ tên không được để trống."
        if self._has_delimiter(rid, clean_name, clean_phone):
            return False, "Thông tin độc giả không được chứa ký tự '|'."
        if self.readers.contains(rid):
            return False, f"Mã độc giả {rid} đã tồn tại."

        new_reader = Reader(rid, clean_name, clean_phone)
        self.readers.insert(new_reader)
        self.undo_stack.push(ADD_READER, UndoPayload(reader_id=rid))
        return True, f"Đã thêm độc giả [{rid}] {clean_name}."

    def delete_reader(self, reader_id: str) -> tuple[bool, str]:
        rid = self._norm(reader_id)
        reader = self.readers.search(rid)
        if reader is None:
            return False, f"Không tìm thấy độc giả có mã {rid}."
        if not reader.active_loans.is_empty():
            return False, f"Không thể xóa độc giả {rid} vì đang giữ sách chưa trả."

        snap = reader.clone()
        self.readers.delete(rid)
        self.undo_stack.push(
            DELETE_READER, UndoPayload(reader_id=rid, reader_snap=snap)
        )
        return True, f"Đã xóa độc giả [{rid}] {snap.full_name}."

    def find_reader(self, reader_id: str) -> Reader | None:
        return self.readers.search(self._norm(reader_id))

    def search_readers_by_name(self, keyword: str) -> list[Reader]:
        return self.readers.search_by_name(keyword.strip())

    def get_reader_loans(
        self, reader_id: str
    ) -> tuple[list[LoanRecord], list[LoanRecord]] | None:
        reader = self.readers.search(self._norm(reader_id))
        if reader is None:
            return None
        return reader.active_loans.to_list(), reader.history.to_list()

    # --- Nghiệp vụ Lưu thông: Mượn, Trả, Đặt trước ---
    def borrow_book(
        self,
        reader_id: str,
        book_id: str,
        borrow_date: str | None = None,
    ) -> tuple[bool, str]:
        try:
            borrow_dt = self._parse_date(borrow_date)
        except ValueError:
            return False, "Ngày mượn không hợp lệ, định dạng chuẩn YYYY-MM-DD."

        rid = self._norm(reader_id)
        bid = self._norm(book_id)

        reader = self.readers.search(rid)
        if reader is None:
            return False, f"Không tìm thấy độc giả {rid}."
        book = self.books.search(bid)
        if book is None:
            return False, f"Không tìm thấy sách {bid}."

        if reader.is_borrowing(bid):
            return False, f"Độc giả {rid} đang giữ sách {bid}, không thể mượn trùng."
        if not reader.can_borrow():
            return (
                False,
                f"Độc giả {rid} đã mượn tối đa {Reader.MAX_LOANS} cuốn sách.",
            )
        if book.available_copies == 0:
            return (
                False,
                f"Sách {bid} đã hết, hiện có {len(book.waitlist)} người đang chờ. Hãy đặt trước.",
            )

        book_snap = book.clone()
        reader_snap = reader.clone()
        rec = self._lend(reader, book, borrow_dt)

        self.undo_stack.push(
            BORROW,
            UndoPayload(
                book_id=bid,
                reader_id=rid,
                book_snap=book_snap,
                reader_snap=reader_snap,
                loan_snap=rec.clone(),
            ),
        )
        return (
            True,
            f"Độc giả [{rid}] đã mượn [{bid}] {book.title}. Hạn trả: {rec.due_date}.",
        )

    def return_book(
        self,
        reader_id: str,
        book_id: str,
        return_date: str | None = None,
    ) -> tuple[bool, str]:
        try:
            ret_dt = self._parse_date(return_date)
        except ValueError:
            return False, "Ngày trả không hợp lệ, định dạng chuẩn YYYY-MM-DD."

        rid = self._norm(reader_id)
        bid = self._norm(book_id)

        reader = self.readers.search(rid)
        if reader is None:
            return False, f"Không tìm thấy độc giả {rid}."
        book = self.books.search(bid)
        if book is None:
            return False, f"Không tìm thấy sách {bid}."
        if not reader.is_borrowing(bid):
            return False, f"Không tìm thấy phiếu mượn hợp lệ của [{rid}] cho sách {bid}."

        book_snap = book.clone()
        reader_snap = reader.clone()
        ret_str = ret_dt.isoformat()

        loan = reader.active_loans.remove_by_book_id(bid)
        assert loan is not None
        hist_rec = reader.history.find_active_by_book_id(bid)
        if hist_rec is not None:
            hist_rec.return_date = ret_str

        late_days = loan.days_overdue(ret_str)
        book.available_copies += 1

        dequeued_id: str | None = None
        dequeued_snap: Reader | None = None
        skipped: list[str] = []

        while not book.waitlist.is_empty():
            next_id = book.waitlist.dequeue()
            if next_id is None:
                break
            next_reader = self.readers.search(next_id)
            if (
                next_reader is not None
                and next_reader.can_borrow()
                and not next_reader.is_borrowing(bid)
            ):
                dequeued_id = next_id
                dequeued_snap = next_reader.clone()
                self._lend(next_reader, book, ret_dt)
                break
            skipped.append(next_id)

        self.undo_stack.push(
            RETURN,
            UndoPayload(
                book_id=bid,
                reader_id=rid,
                book_snap=book_snap,
                reader_snap=reader_snap,
                loan_snap=loan.clone(),
                dequeued_reader_id=dequeued_id,
                dequeued_reader_snap=dequeued_snap,
            ),
        )

        msg = f"Đã trả sách [{bid}] {book.title}."
        if late_days > 0:
            msg += f" Trả trễ {late_days} ngày."
        if skipped:
            msg += f" Bỏ qua hàng đợi không hợp lệ: {', '.join(skipped)}."
        if dequeued_id is not None:
            msg += f" Đã chuyển sách cho độc giả đứng đầu hàng đợi [{dequeued_id}]."
        return True, msg

    def reserve_book(self, reader_id: str, book_id: str) -> tuple[bool, str]:
        rid = self._norm(reader_id)
        bid = self._norm(book_id)

        reader = self.readers.search(rid)
        if reader is None:
            return False, f"Không tìm thấy độc giả {rid}."
        book = self.books.search(bid)
        if book is None:
            return False, f"Không tìm thấy sách {bid}."

        if book.available_copies > 0:
            return False, "Sách vẫn còn bản khả dụng, hãy mượn trực tiếp."
        if reader.is_borrowing(bid):
            return False, f"Độc giả {rid} đang giữ sách {bid}, không cần đặt trước."
        if book.waitlist.contains(rid):
            return False, f"Độc giả {rid} đã có trong hàng đợi đặt trước sách {bid}."

        book_snap = book.clone()
        book.waitlist.enqueue(rid)
        pos = book.waitlist.position(rid)

        self.undo_stack.push(
            RESERVE,
            UndoPayload(book_id=bid, reader_id=rid, book_snap=book_snap),
        )
        return True, f"Đã đặt trước sách [{bid}] cho [{rid}] (Vị trí: {pos})."

    def cancel_reservation(self, reader_id: str, book_id: str) -> tuple[bool, str]:
        rid = self._norm(reader_id)
        bid = self._norm(book_id)

        book = self.books.search(bid)
        if book is None:
            return False, f"Không tìm thấy sách {bid}."

        book_snap = book.clone()
        if not book.waitlist.remove(rid):
            return False, f"Không tìm thấy độc giả {rid} trong hàng đợi sách {bid}."

        self.undo_stack.push(
            CANCEL_RESERVE,
            UndoPayload(book_id=bid, reader_id=rid, book_snap=book_snap),
        )
        return True, f"Đã hủy đặt trước của [{rid}] cho sách [{bid}]."

    # --- Thống kê ---
    def top_k_borrowed(self, k: int) -> list[Book]:
        heap = BookMaxHeap(self.books.inorder())
        return heap.extract_top_k(k)

    def overdue_loans(
        self, on_date: str | None = None
    ) -> list[tuple[Reader, LoanRecord, int]]:
        check_str = self._parse_date(on_date).isoformat()
        results: list[tuple[Reader, LoanRecord, int]] = []
        for reader in self.readers.inorder():
            for rec in reader.active_loans:
                late = rec.days_overdue(check_str)
                if late > 0:
                    results.append((reader, rec, late))
        return results

    # --- Hoàn tác (Undo) ---
    def undo_last_action(self) -> tuple[bool, str]:
        node = self.undo_stack.pop()
        if node is None:
            return False, "Không còn thao tác để hoàn tác."

        act = node.action_type
        p = node.payload

        if act == ADD_BOOK and p.book_id is not None:
            self.books.delete(p.book_id)
            return True, f"Đã hoàn tác: Thêm sách [{p.book_id}]."

        if act == ADD_READER and p.reader_id is not None:
            self.readers.delete(p.reader_id)
            return True, f"Đã hoàn tác: Thêm độc giả [{p.reader_id}]."

        if act in (DELETE_BOOK, UPDATE_BOOK, RESERVE, CANCEL_RESERVE):
            assert p.book_snap is not None
            self._replace_book(p.book_snap)
            return True, f"Đã hoàn tác thao tác {act} cho sách [{p.book_snap.book_id}]."

        if act == DELETE_READER:
            assert p.reader_snap is not None
            self.readers.insert(p.reader_snap)
            return True, f"Đã hoàn tác: Xóa độc giả [{p.reader_snap.reader_id}]."

        if act in (BORROW, RETURN):
            assert p.book_snap is not None and p.reader_snap is not None
            self._replace_book(p.book_snap)
            self._replace_reader(p.reader_snap)
            if p.dequeued_reader_snap is not None:
                self._replace_reader(p.dequeued_reader_snap)
            return True, f"Đã hoàn tác thao tác {act}."

        return False, f"Không hỗ trợ hoàn tác loại thao tác: {act}."

    # --- Lưu và nạp dữ liệu tệp văn bản thuần ---
    def save_to_file(self, path: str = DATA_FILE) -> tuple[bool, str]:
        try:
            with open(path, "w", encoding="utf-8") as f:
                for book in self.books.inorder():
                    wait_str = ",".join(book.waitlist.to_list())
                    f.write(
                        f"BOOK|{book.book_id}|{book.title}|{book.author}|"
                        f"{book.year}|{book.total_copies}|{book.available_copies}|"
                        f"{book.borrow_count}|{wait_str}\n"
                    )

                for reader in self.readers.inorder():
                    f.write(
                        f"READER|{reader.reader_id}|{reader.full_name}|{reader.phone}\n"
                    )
                    for rec in reader.active_loans:
                        f.write(
                            f"ACTIVE|{rec.book_id}|{rec.book_title}|"
                            f"{rec.borrow_date}|{rec.due_date}|\n"
                        )
                    for rec in reader.history:
                        ret_val = rec.return_date if rec.return_date is not None else ""
                        f.write(
                            f"HISTORY|{rec.book_id}|{rec.book_title}|"
                            f"{rec.borrow_date}|{rec.due_date}|{ret_val}\n"
                        )
            return True, f"Đã lưu dữ liệu thành công vào {path}."
        except OSError as exc:
            return False, f"Lỗi khi lưu tệp {path}: {exc}"

    @staticmethod
    def _flush_reader_loans(
        reader: Reader | None,
        pending_active: list[LoanRecord],
        pending_history: list[LoanRecord],
    ) -> None:
        if reader is None:
            return
        # Duyệt ngược danh sách trước khi gọi add_first để bảo toàn thứ tự thời gian
        for i in range(len(pending_active) - 1, -1, -1):
            reader.active_loans.add_first(pending_active[i])
        for i in range(len(pending_history) - 1, -1, -1):
            reader.history.add_first(pending_history[i])

    def load_from_file(self, path: str = DATA_FILE) -> tuple[bool, str]:
        new_books = BookAVLTree()
        new_readers = ReaderAVLTree()

        current_reader: Reader | None = None
        pending_active: list[LoanRecord] = []
        pending_history: list[LoanRecord] = []

        try:
            with open(path, "r", encoding="utf-8") as f:
                for raw_line in f:
                    line = raw_line.rstrip("\r\n")
                    if not line:
                        continue
                    parts = line.split("|")
                    tag = parts[0]

                    if tag == "BOOK":
                        if len(parts) != 9:
                            raise ValueError("Dòng BOOK sai số cột.")
                        bid = self._norm(parts[1])
                        year = int(parts[4])
                        total = int(parts[5])
                        available = int(parts[6])
                        borrow_cnt = int(parts[7])
                        if total < 1 or available < 0 or available > total or borrow_cnt < 0:
                            raise ValueError("Số lượng sách trong tệp không hợp lệ.")
                        book = Book(bid, parts[2], parts[3], year, total)
                        book.available_copies = available
                        book.borrow_count = borrow_cnt
                        if parts[8]:
                            for wait_rid in parts[8].split(","):
                                if wait_rid.strip():
                                    book.waitlist.enqueue(self._norm(wait_rid))
                        if not new_books.insert(book):
                            raise ValueError(f"Trùng mã sách {bid} trong tệp.")

                    elif tag == "READER":
                        if len(parts) != 4:
                            raise ValueError("Dòng READER sai số cột.")
                        self._flush_reader_loans(
                            current_reader, pending_active, pending_history
                        )
                        pending_active = []
                        pending_history = []
                        rid = self._norm(parts[1])
                        current_reader = Reader(rid, parts[2], parts[3])
                        if not new_readers.insert(current_reader):
                            raise ValueError(f"Trùng mã độc giả {rid} trong tệp.")

                    elif tag == "ACTIVE":
                        if current_reader is None or len(parts) != 6:
                            raise ValueError("Dòng ACTIVE không hợp lệ.")
                        pending_active.append(
                            LoanRecord(
                                self._norm(parts[1]),
                                parts[2],
                                parts[3],
                                parts[4],
                                None,
                            )
                        )

                    elif tag == "HISTORY":
                        if current_reader is None or len(parts) != 6:
                            raise ValueError("Dòng HISTORY không hợp lệ.")
                        ret_date = parts[5] if parts[5] else None
                        pending_history.append(
                            LoanRecord(
                                self._norm(parts[1]),
                                parts[2],
                                parts[3],
                                parts[4],
                                ret_date,
                            )
                        )
                    else:
                        raise ValueError(f"Thẻ dữ liệu không xác định: {tag}")

            self._flush_reader_loans(current_reader, pending_active, pending_history)
            self.books = new_books
            self.readers = new_readers
            self.undo_stack.clear()
            return True, f"Đã nạp dữ liệu thành công từ {path}."
        except (OSError, ValueError, IndexError) as exc:
            return False, f"Lỗi khi đọc tệp {path}: {exc}"


if __name__ == "__main__":
    import os
    import tempfile

    lib = LibraryManager()

    # TC01: Thêm sách mới
    ok, _ = lib.add_book("b001", "Giải thuật", "CLRS", 2022, 2)
    b1 = lib.find_book("B001")
    assert ok and b1 is not None and b1.available_copies == 2

    # TC02: Thêm sách trùng mã
    ok, msg = lib.add_book("B001", "CTDL", "Aho", 2020, 1)
    assert not ok and "B001" in msg

    # Thêm độc giả R001..R004
    for rid, name in [
        ("R001", "Nguyễn Văn A"),
        ("R002", "Trần Thị B"),
        ("R003", "Lê Văn C"),
        ("R004", "Phạm Thị D"),
    ]:
        ok, _ = lib.add_reader(rid, name, "0901234567")
        assert ok

    # TC03: R001 mượn B001 ngày 2026-11-25 -> available=1, due=2026-12-09
    ok, _ = lib.borrow_book("r001", "b001", "2026-11-25")
    assert ok and b1.available_copies == 1
    r1 = lib.find_reader("R001")
    assert r1 is not None and r1.active_loans.head is not None
    assert r1.active_loans.head.record.due_date == "2026-12-09"

    # TC04: R001 mượn trùng B001 -> False
    ok, _ = lib.borrow_book("R001", "B001", "2026-11-26")
    assert not ok

    # Kiểm thử trường hợp biên: đặt trước khi sách còn -> False
    ok, _ = lib.reserve_book("R003", "B001")
    assert not ok

    # TC05: R002 mượn B001 (available=0); R003 và R004 đặt trước FIFO
    ok, _ = lib.borrow_book("R002", "B001", "2026-11-26")
    assert ok and b1.available_copies == 0
    ok, _ = lib.reserve_book("R003", "B001")
    assert ok
    ok, _ = lib.reserve_book("R001", "B001")  # R001 đang giữ B001 -> từ chối
    assert not ok
    ok, _ = lib.reserve_book("R004", "B001")
    assert ok
    assert b1.waitlist.to_list() == ["R003", "R004"]

    # Đặt trước trùng lặp -> False
    ok, _ = lib.reserve_book("R003", "B001")
    assert not ok

    # TC06: R001 trả B001 ngày 2026-12-12 (trễ 3 ngày) -> chuyển cho R003
    ok, msg = lib.return_book("R001", "B001", "2026-12-12")
    assert ok and "3" in msg
    r3 = lib.find_reader("R003")
    assert r3 is not None and r3.is_borrowing("B001")
    assert b1.available_copies == 0
    assert b1.waitlist.to_list() == ["R004"]

    # Hoàn tác (Undo) thao tác trả sách có tự động chuyển hàng đợi
    ok, _ = lib.undo_last_action()
    assert ok
    r1 = lib.find_reader("R001")
    r3 = lib.find_reader("R003")
    b1 = lib.find_book("B001")
    assert r1 is not None and r1.is_borrowing("B001")
    assert r3 is not None and not r3.is_borrowing("B001")
    assert b1 is not None and b1.waitlist.to_list() == ["R003", "R004"]

    # Thực hiện trả lại để tiếp tục kiểm thử thống kê
    ok, _ = lib.return_book("R001", "B001", "2026-12-12")
    assert ok

    # TC07: Thêm B002..B004, kiểm tra Merge Sort & BookMaxHeap Top-K
    assert lib.add_book("B002", "Cơ sở dữ liệu", "Elmasri", 2018, 3)[0]
    assert lib.add_book("B003", "Hệ điều hành", "Tanenbaum", 2020, 2)[0]
    assert lib.add_book("B004", "Mạng máy tính", "Kurose", 2018, 1)[0]
    assert lib.borrow_book("R001", "B002", "2026-12-01")[0]

    by_borrow = lib.list_books("borrow_count", descending=True)
    assert all(
        by_borrow[i].borrow_count >= by_borrow[i + 1].borrow_count
        for i in range(len(by_borrow) - 1)
    )
    by_year = lib.list_books("year", descending=False)
    assert all(
        by_year[i].year <= by_year[i + 1].year for i in range(len(by_year) - 1)
    )
    # Kiểm tra tính ổn định: hai sách năm 2018 giữ nguyên thứ tự B002 trước B004
    years_2018 = [b.book_id for b in by_year if b.year == 2018]
    assert years_2018 == ["B002", "B004"]

    top2 = lib.top_k_borrowed(2)
    assert len(top2) == 2 and top2[0].book_id == "B001"

    # TC08: Xóa sách B004 chưa mượn -> Undo khôi phục
    assert lib.delete_book("B004")[0]
    assert lib.find_book("B004") is None
    assert lib.undo_last_action()[0]
    assert lib.find_book("B004") is not None

    # Chặn xóa sách đang mượn & độc giả đang giữ sách
    assert not lib.delete_book("B001")[0]
    assert not lib.delete_reader("R003")[0]

    # Undo trên ngăn xếp rỗng -> False
    empty_lib = LibraryManager()
    assert not empty_lib.undo_last_action()[0]

    # Kiểm tra danh sách quá hạn
    assert len(lib.overdue_loans("2027-01-01")) > 0

    # Kiểm thử lưu và nạp lại từ tệp tạm (bảo toàn waitlist và thứ tự history)
    fd, tmp_path = tempfile.mkstemp(prefix="lib_test_", suffix=".txt")
    os.close(fd)
    try:
        assert lib.save_to_file(tmp_path)[0]
        loaded = LibraryManager()
        assert loaded.load_from_file(tmp_path)[0]

        assert [b.book_id for b in loaded.list_books()] == [
            b.book_id for b in lib.list_books()
        ]
        b1_loaded = loaded.find_book("B001")
        assert b1_loaded is not None and b1_loaded.waitlist.to_list() == ["R004"]

        orig_loans = lib.get_reader_loans("R001")
        load_loans = loaded.get_reader_loans("R001")
        assert orig_loans is not None and load_loans is not None
        assert [
            (r.book_id, r.borrow_date, r.return_date) for r in load_loans[1]
        ] == [(r.book_id, r.borrow_date, r.return_date) for r in orig_loans[1]]
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    print("library.py OK")
