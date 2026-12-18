from __future__ import annotations

from datetime import date
from typing import Iterator


class LoanRecord:
    """Bản ghi thông tin một lượt mượn/trả sách của độc giả."""

    def __init__(
        self,
        book_id: str,
        book_title: str,
        borrow_date: str,
        due_date: str,
        return_date: str | None = None,
    ) -> None:
        self.book_id: str = book_id
        self.book_title: str = book_title
        self.borrow_date: str = borrow_date
        self.due_date: str = due_date
        self.return_date: str | None = return_date

    def is_returned(self) -> bool:
        """Kiểm tra phiếu mượn đã được trả hay chưa."""
        return self.return_date is not None

    def days_overdue(self, on_date: str) -> int:
        """Tính số ngày quá hạn tại ngày on_date (định dạng YYYY-MM-DD)."""
        due = date.fromisoformat(self.due_date)
        check = date.fromisoformat(on_date)
        diff = (check - due).days
        return diff if diff > 0 else 0

    def clone(self) -> LoanRecord:
        """Tạo bản sao độc lập của phiếu mượn."""
        return LoanRecord(
            book_id=self.book_id,
            book_title=self.book_title,
            borrow_date=self.borrow_date,
            due_date=self.due_date,
            return_date=self.return_date,
        )

    def __str__(self) -> str:
        status = f"Đã trả: {self.return_date}" if self.return_date else "Đang mượn"
        return (
            f"[{self.book_id}] {self.book_title} | Mượn: {self.borrow_date} "
            f"| Hạn: {self.due_date} | {status}"
        )


class LoanNode:
    """Nút trong danh sách liên kết đơn lưu phiếu mượn."""

    def __init__(self, record: LoanRecord) -> None:
        self.record: LoanRecord = record
        self.next: LoanNode | None = None


class LoanLinkedList:
    """Danh sách liên kết đơn lưu sách đang mượn hoặc lịch sử giao dịch."""

    def __init__(self) -> None:
        self.head: LoanNode | None = None
        self.size: int = 0

    def add_first(self, record: LoanRecord) -> None:
        """Chèn bản ghi mới nhất lên đầu danh sách trong O(1)."""
        new_node = LoanNode(record)
        new_node.next = self.head
        self.head = new_node
        self.size += 1

    def find_by_book_id(self, book_id: str) -> LoanRecord | None:
        """Tìm bản ghi gần nhất theo book_id (bản ghi đầu tiên khớp)."""
        curr = self.head
        while curr is not None:
            if curr.record.book_id == book_id:
                return curr.record
            curr = curr.next
        return None

    def find_active_by_book_id(self, book_id: str) -> LoanRecord | None:
        """Tìm bản ghi chưa trả đầu tiên theo book_id để cập nhật ngày trả."""
        curr = self.head
        while curr is not None:
            if curr.record.book_id == book_id and not curr.record.is_returned():
                return curr.record
            curr = curr.next
        return None

    def remove_by_book_id(self, book_id: str) -> LoanRecord | None:
        """Gỡ bản ghi đầu tiên khớp book_id bằng 2 con trỏ prev/curr trong O(m)."""
        prev: LoanNode | None = None
        curr = self.head
        while curr is not None:
            if curr.record.book_id == book_id:
                if prev is None:
                    self.head = curr.next
                else:
                    prev.next = curr.next
                self.size -= 1
                return curr.record
            prev = curr
            curr = curr.next
        return None

    def contains(self, book_id: str) -> bool:
        """Kiểm tra danh sách có chứa bản ghi của book_id hay không."""
        return self.find_by_book_id(book_id) is not None

    def is_empty(self) -> bool:
        return self.size == 0

    def __len__(self) -> int:
        return self.size

    def __iter__(self) -> Iterator[LoanRecord]:
        curr = self.head
        while curr is not None:
            yield curr.record
            curr = curr.next

    def to_list(self) -> list[LoanRecord]:
        """Xuất toàn bộ bản ghi theo thứ tự từ head đến cuối danh sách."""
        result: list[LoanRecord] = []
        curr = self.head
        while curr is not None:
            result.append(curr.record)
            curr = curr.next
        return result

    def clone(self) -> LoanLinkedList:
        """Tạo bản sao độc lập bảo toàn nguyên thứ tự danh sách liên kết."""
        copied = LoanLinkedList()
        tail: LoanNode | None = None
        curr = self.head
        while curr is not None:
            new_node = LoanNode(curr.record.clone())
            if copied.head is None:
                copied.head = new_node
                tail = new_node
            else:
                assert tail is not None
                tail.next = new_node
                tail = new_node
            copied.size += 1
            curr = curr.next
        return copied


class Reader:
    """Thực thể hồ sơ độc giả."""

    MAX_LOANS: int = 5

    def __init__(self, reader_id: str, full_name: str, phone: str) -> None:
        self.reader_id: str = reader_id
        self.full_name: str = full_name
        self.phone: str = phone
        self.active_loans: LoanLinkedList = LoanLinkedList()
        self.history: LoanLinkedList = LoanLinkedList()

    def can_borrow(self) -> bool:
        """Kiểm tra độc giả còn hạn mức mượn (< 5 cuốn) hay không."""
        return len(self.active_loans) < self.MAX_LOANS

    def is_borrowing(self, book_id: str) -> bool:
        """Kiểm tra độc giả có đang giữ mã sách này hay không."""
        return self.active_loans.contains(book_id)

    def clone(self) -> Reader:
        """Tạo bản sao độc lập của Reader (Deep Copy thủ công)."""
        copied = Reader(
            reader_id=self.reader_id,
            full_name=self.full_name,
            phone=self.phone,
        )
        copied.active_loans = self.active_loans.clone()
        copied.history = self.history.clone()
        return copied

    def __str__(self) -> str:
        return (
            f"[{self.reader_id}] {self.full_name} | SĐT: {self.phone} "
            f"| Đang mượn: {len(self.active_loans)}/{self.MAX_LOANS} "
            f"| Tổng lượt mượn: {len(self.history)}"
        )


class ReaderAVLNode:
    """Nút trên cây AVL lưu trữ độc giả theo reader_id."""

    def __init__(self, reader: Reader) -> None:
        self.reader: Reader = reader
        self.left: ReaderAVLNode | None = None
        self.right: ReaderAVLNode | None = None
        self.height: int = 1


class ReaderAVLTree:
    """Cây nhị phân tìm kiếm cân bằng AVL quản lý hồ sơ độc giả."""

    def __init__(self) -> None:
        self.root: ReaderAVLNode | None = None
        self.size: int = 0

    # --- Các hàm hỗ trợ cân bằng cây AVL ---
    def _height(self, node: ReaderAVLNode | None) -> int:
        return node.height if node is not None else 0

    def _balance(self, node: ReaderAVLNode | None) -> int:
        if node is None:
            return 0
        return self._height(node.left) - self._height(node.right)

    def _update_height(self, node: ReaderAVLNode) -> None:
        node.height = 1 + max(self._height(node.left), self._height(node.right))

    def _rotate_right(self, y: ReaderAVLNode) -> ReaderAVLNode:
        x = y.left
        assert x is not None
        t2 = x.right

        x.right = y
        y.left = t2

        self._update_height(y)
        self._update_height(x)
        return x

    def _rotate_left(self, x: ReaderAVLNode) -> ReaderAVLNode:
        y = x.right
        assert y is not None
        t2 = y.left

        y.left = x
        x.right = t2

        self._update_height(x)
        self._update_height(y)
        return y

    def _rebalance(self, node: ReaderAVLNode) -> ReaderAVLNode:
        self._update_height(node)
        bf = self._balance(node)

        # Trường hợp Left-Left (LL)
        if bf > 1 and self._balance(node.left) >= 0:
            return self._rotate_right(node)

        # Trường hợp Left-Right (LR)
        if bf > 1 and self._balance(node.left) < 0:
            assert node.left is not None
            node.left = self._rotate_left(node.left)
            return self._rotate_right(node)

        # Trường hợp Right-Right (RR)
        if bf < -1 and self._balance(node.right) <= 0:
            return self._rotate_left(node)

        # Trường hợp Right-Left (RL)
        if bf < -1 and self._balance(node.right) > 0:
            assert node.right is not None
            node.right = self._rotate_right(node.right)
            return self._rotate_left(node)

        return node

    # --- Các hàm đệ quy chèn, xóa, duyệt ---
    def _insert(self, node: ReaderAVLNode | None, reader: Reader) -> ReaderAVLNode:
        if node is None:
            return ReaderAVLNode(reader)

        if reader.reader_id < node.reader.reader_id:
            node.left = self._insert(node.left, reader)
        elif reader.reader_id > node.reader.reader_id:
            node.right = self._insert(node.right, reader)
        else:
            return node

        return self._rebalance(node)

    def _min_value_node(self, node: ReaderAVLNode) -> ReaderAVLNode:
        curr = node
        while curr.left is not None:
            curr = curr.left
        return curr

    def _delete(self, node: ReaderAVLNode | None, reader_id: str) -> ReaderAVLNode | None:
        if node is None:
            return None

        if reader_id < node.reader.reader_id:
            node.left = self._delete(node.left, reader_id)
        elif reader_id > node.reader.reader_id:
            node.right = self._delete(node.right, reader_id)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left

            # Nút có 2 con: thế mạng bằng nút nhỏ nhất nhánh phải
            succ = self._min_value_node(node.right)
            node.reader = succ.reader
            node.right = self._delete(node.right, succ.reader.reader_id)

        return self._rebalance(node)

    def _inorder(self, node: ReaderAVLNode | None, result: list[Reader]) -> None:
        if node is None:
            return
        self._inorder(node.left, result)
        result.append(node.reader)
        self._inorder(node.right, result)

    # --- Giao diện công khai ---
    def insert(self, reader: Reader) -> bool:
        """Chèn độc giả mới vào cây AVL; trả về False nếu reader_id đã tồn tại."""
        if self.search(reader.reader_id) is not None:
            return False
        self.root = self._insert(self.root, reader)
        self.size += 1
        return True

    def delete(self, reader_id: str) -> Reader | None:
        """Xóa độc giả theo mã và trả về đối tượng Reader đã xóa, hoặc None nếu không thấy."""
        target = self.search(reader_id)
        if target is None:
            return None
        self.root = self._delete(self.root, reader_id)
        self.size -= 1
        return target

    def search(self, reader_id: str) -> Reader | None:
        """Tìm độc giả chính xác theo mã bằng vòng lặp trong O(log n)."""
        curr = self.root
        while curr is not None:
            if reader_id == curr.reader.reader_id:
                return curr.reader
            curr = curr.left if reader_id < curr.reader.reader_id else curr.right
        return None

    def contains(self, reader_id: str) -> bool:
        return self.search(reader_id) is not None

    def search_by_name(self, keyword: str) -> list[Reader]:
        """Tìm độc giả theo từ khóa họ tên (không phân biệt hoa/thường) trong O(n)."""
        lower_key = keyword.lower()
        all_readers = self.inorder()
        matches: list[Reader] = []
        for reader in all_readers:
            if lower_key in reader.full_name.lower():
                matches.append(reader)
        return matches

    def inorder(self) -> list[Reader]:
        """Duyệt trung thứ tự trả về danh sách độc giả tăng dần theo reader_id."""
        result: list[Reader] = []
        self._inorder(self.root, result)
        return result

    def is_empty(self) -> bool:
        return self.size == 0

    def __len__(self) -> int:
        return self.size

    def height(self) -> int:
        return self._height(self.root)


if __name__ == "__main__":
    import math

    def _check_balanced(node: ReaderAVLNode | None) -> int:
        if node is None:
            return 0
        lh = _check_balanced(node.left)
        rh = _check_balanced(node.right)
        assert node.height == 1 + max(lh, rh)
        assert abs(lh - rh) <= 1
        if node.left is not None:
            assert node.left.reader.reader_id < node.reader.reader_id
        if node.right is not None:
            assert node.right.reader.reader_id > node.reader.reader_id
        return node.height

    # Kiểm thử LoanRecord & LoanLinkedList
    r1 = LoanRecord("B001", "Sách 1", "2026-11-20", "2026-12-04", "2026-12-03")
    r2 = LoanRecord("B002", "Sách 2", "2026-11-25", "2026-12-09")
    r3 = LoanRecord("B003", "Sách 3", "2026-11-28", "2026-12-12")
    assert r1.is_returned() and not r2.is_returned()
    assert r2.days_overdue("2026-12-09") == 0
    assert r2.days_overdue("2026-12-12") == 3

    ll = LoanLinkedList()
    assert ll.is_empty() and len(ll) == 0
    ll.add_first(r1)
    ll.add_first(r2)
    ll.add_first(r3)
    # Thứ tự add_first: r3 -> r2 -> r1
    assert [rec.book_id for rec in ll] == ["B003", "B002", "B001"]
    assert ll.find_active_by_book_id("B001") is None
    assert ll.find_active_by_book_id("B002") is r2

    # Bản sao clone giữ nguyên thứ tự và độc lập
    ll_clone = ll.clone()
    assert [rec.book_id for rec in ll_clone] == ["B003", "B002", "B001"]

    # Xóa giữa, đầu, cuối và mã không tồn tại
    assert ll.remove_by_book_id("B002") is r2
    assert ll.remove_by_book_id("B003") is r3
    assert ll.remove_by_book_id("B001") is r1
    assert ll.remove_by_book_id("B999") is None
    assert ll.is_empty()
    assert [rec.book_id for rec in ll_clone] == ["B003", "B002", "B001"]

    # Kiểm thử giới hạn 5 cuốn của Reader
    reader = Reader("R001", "Nguyễn Văn A", "0901234567")
    for idx in range(1, 6):
        assert reader.can_borrow()
        rec = LoanRecord(f"B{idx:03d}", f"Sách {idx}", "2026-12-01", "2026-12-15")
        reader.active_loans.add_first(rec)
        reader.history.add_first(rec.clone())
    assert not reader.can_borrow()
    assert reader.is_borrowing("B003") and not reader.is_borrowing("B999")

    reader_snap = reader.clone()
    reader.full_name = "Đã đổi tên"
    reader.active_loans.remove_by_book_id("B001")
    assert reader_snap.full_name == "Nguyễn Văn A"
    assert len(reader_snap.active_loans) == 5

    # Kiểm thử ReaderAVLTree với 100 phần tử tăng dần
    rtree = ReaderAVLTree()
    for i in range(1, 101):
        rid = f"R{i:03d}"
        assert rtree.insert(Reader(rid, f"Độc giả {i}", f"090000{i:04d}"))

    assert len(rtree) == 100
    _check_balanced(rtree.root)
    assert rtree.height() <= 1.44 * math.log2(100) + 2
    assert rtree.insert(Reader("R050", "Trùng", "000")) is False

    ordered = rtree.inorder()
    assert [rd.reader_id for rd in ordered] == [f"R{i:03d}" for i in range(1, 101)]
    assert len(rtree.search_by_name("độc giả 10")) == 2  # Độc giả 10 và Độc giả 100

    for del_id in ["R001", "R064", "R032", "R050", "R100", "R015", "R088"]:
        removed = rtree.delete(del_id)
        assert removed is not None and removed.reader_id == del_id
        _check_balanced(rtree.root)
    assert rtree.delete("R999") is None
    assert len(rtree) == 93
    rem_ids = [rd.reader_id for rd in rtree.inorder()]
    assert all(rem_ids[i] < rem_ids[i + 1] for i in range(len(rem_ids) - 1))

    print("reader.py OK")
