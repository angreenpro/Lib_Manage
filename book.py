from __future__ import annotations


class QueueNode:
    """Nút trong hàng đợi đặt trước sách."""

    def __init__(self, reader_id: str) -> None:
        self.reader_id: str = reader_id
        self.next: QueueNode | None = None


class ReservationQueue:
    """Hàng đợi FIFO lưu mã độc giả đặt trước sách."""

    def __init__(self) -> None:
        self.front: QueueNode | None = None  # Đầu hàng đợi (đăng ký sớm nhất)
        self.rear: QueueNode | None = None   # Cuối hàng đợi (đăng ký muộn nhất)
        self.size: int = 0

    def enqueue(self, reader_id: str) -> None:
        """Thêm mã độc giả vào cuối hàng đợi trong O(1)."""
        new_node = QueueNode(reader_id)
        if self.rear is None:
            self.front = new_node
            self.rear = new_node
        else:
            self.rear.next = new_node
            self.rear = new_node
        self.size += 1

    def dequeue(self) -> str | None:
        """Lấy và xóa mã độc giả ở đầu hàng đợi trong O(1)."""
        if self.front is None:
            return None
        removed = self.front
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        self.size -= 1
        return removed.reader_id

    def peek(self) -> str | None:
        """Xem mã độc giả đứng đầu hàng đợi mà không xóa."""
        return self.front.reader_id if self.front is not None else None

    def is_empty(self) -> bool:
        return self.size == 0

    def __len__(self) -> int:
        return self.size

    def contains(self, reader_id: str) -> bool:
        """Kiểm tra độc giả đã có trong hàng đợi hay chưa."""
        curr = self.front
        while curr is not None:
            if curr.reader_id == reader_id:
                return True
            curr = curr.next
        return False

    def remove(self, reader_id: str) -> bool:
        """Hủy đặt trước cho một độc giả ở vị trí bất kỳ trong O(q)."""
        prev: QueueNode | None = None
        curr = self.front
        while curr is not None:
            if curr.reader_id == reader_id:
                if prev is None:
                    self.front = curr.next
                else:
                    prev.next = curr.next
                if curr is self.rear:
                    self.rear = prev
                self.size -= 1
                return True
            prev = curr
            curr = curr.next
        return False

    def position(self, reader_id: str) -> int:
        """Trả về vị trí 1-based của độc giả trong hàng đợi, hoặc 0 nếu không có."""
        idx = 1
        curr = self.front
        while curr is not None:
            if curr.reader_id == reader_id:
                return idx
            curr = curr.next
            idx += 1
        return 0

    def to_list(self) -> list[str]:
        """Xuất danh sách mã độc giả từ đầu đến cuối hàng đợi."""
        result: list[str] = []
        curr = self.front
        while curr is not None:
            result.append(curr.reader_id)
            curr = curr.next
        return result

    def clone(self) -> ReservationQueue:
        """Tạo bản sao độc lập của hàng đợi phục vụ hoàn tác (Undo)."""
        copied = ReservationQueue()
        curr = self.front
        while curr is not None:
            copied.enqueue(curr.reader_id)
            curr = curr.next
        return copied


class Book:
    """Thực thể đầu sách trong thư viện."""

    def __init__(
        self,
        book_id: str,
        title: str,
        author: str,
        year: int,
        total_copies: int,
    ) -> None:
        self.book_id: str = book_id
        self.title: str = title
        self.author: str = author
        self.year: int = year
        self.total_copies: int = total_copies
        self.available_copies: int = total_copies
        self.borrow_count: int = 0
        self.waitlist: ReservationQueue = ReservationQueue()

    def is_available(self) -> bool:
        """Kiểm tra sách còn bản khả dụng trên kệ hay không."""
        return self.available_copies > 0

    def clone(self) -> Book:
        """Tạo bản sao độc lập của đối tượng Book (Deep Copy thủ công)."""
        copied = Book(
            book_id=self.book_id,
            title=self.title,
            author=self.author,
            year=self.year,
            total_copies=self.total_copies,
        )
        copied.available_copies = self.available_copies
        copied.borrow_count = self.borrow_count
        copied.waitlist = self.waitlist.clone()
        return copied

    def __str__(self) -> str:
        return (
            f"[{self.book_id}] {self.title} | Tác giả: {self.author} "
            f"| Năm: {self.year} | Còn: {self.available_copies}/{self.total_copies} "
            f"| Lượt mượn: {self.borrow_count} | Đang chờ: {len(self.waitlist)}"
        )


class BookAVLNode:
    """Nút trên cây AVL lưu trữ sách theo book_id."""

    def __init__(self, book: Book) -> None:
        self.book: Book = book
        self.left: BookAVLNode | None = None
        self.right: BookAVLNode | None = None
        self.height: int = 1


class BookAVLTree:
    """Cây nhị phân tìm kiếm cân bằng AVL quản lý danh mục sách."""

    def __init__(self) -> None:
        self.root: BookAVLNode | None = None
        self.size: int = 0

    # --- Các hàm hỗ trợ cân bằng cây AVL ---
    def _height(self, node: BookAVLNode | None) -> int:
        return node.height if node is not None else 0

    def _balance(self, node: BookAVLNode | None) -> int:
        if node is None:
            return 0
        return self._height(node.left) - self._height(node.right)

    def _update_height(self, node: BookAVLNode) -> None:
        node.height = 1 + max(self._height(node.left), self._height(node.right))

    def _rotate_right(self, y: BookAVLNode) -> BookAVLNode:
        x = y.left
        assert x is not None
        t2 = x.right

        x.right = y
        y.left = t2

        self._update_height(y)
        self._update_height(x)
        return x

    def _rotate_left(self, x: BookAVLNode) -> BookAVLNode:
        y = x.right
        assert y is not None
        t2 = y.left

        y.left = x
        x.right = t2

        self._update_height(x)
        self._update_height(y)
        return y

    def _rebalance(self, node: BookAVLNode) -> BookAVLNode:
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
    def _insert(self, node: BookAVLNode | None, book: Book) -> BookAVLNode:
        if node is None:
            return BookAVLNode(book)

        if book.book_id < node.book.book_id:
            node.left = self._insert(node.left, book)
        elif book.book_id > node.book.book_id:
            node.right = self._insert(node.right, book)
        else:
            return node

        return self._rebalance(node)

    def _min_value_node(self, node: BookAVLNode) -> BookAVLNode:
        curr = node
        while curr.left is not None:
            curr = curr.left
        return curr

    def _delete(self, node: BookAVLNode | None, book_id: str) -> BookAVLNode | None:
        if node is None:
            return None

        if book_id < node.book.book_id:
            node.left = self._delete(node.left, book_id)
        elif book_id > node.book.book_id:
            node.right = self._delete(node.right, book_id)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left

            # Nút có 2 con: thế mạng bằng nút nhỏ nhất nhánh phải
            succ = self._min_value_node(node.right)
            node.book = succ.book
            node.right = self._delete(node.right, succ.book.book_id)

        return self._rebalance(node)

    def _inorder(self, node: BookAVLNode | None, result: list[Book]) -> None:
        if node is None:
            return
        self._inorder(node.left, result)
        result.append(node.book)
        self._inorder(node.right, result)

    # --- Giao diện công khai ---
    def insert(self, book: Book) -> bool:
        """Chèn sách mới vào cây AVL; trả về False nếu book_id đã tồn tại."""
        if self.search(book.book_id) is not None:
            return False
        self.root = self._insert(self.root, book)
        self.size += 1
        return True

    def delete(self, book_id: str) -> Book | None:
        """Xóa sách theo mã và trả về đối tượng Book đã xóa, hoặc None nếu không thấy."""
        target = self.search(book_id)
        if target is None:
            return None
        self.root = self._delete(self.root, book_id)
        self.size -= 1
        return target

    def search(self, book_id: str) -> Book | None:
        """Tìm sách chính xác theo mã bằng vòng lặp trong O(log n)."""
        curr = self.root
        while curr is not None:
            if book_id == curr.book.book_id:
                return curr.book
            curr = curr.left if book_id < curr.book.book_id else curr.right
        return None

    def contains(self, book_id: str) -> bool:
        return self.search(book_id) is not None

    def search_by_title(self, keyword: str) -> list[Book]:
        """Tìm sách theo từ khóa tên sách (không phân biệt hoa/thường) trong O(n)."""
        lower_key = keyword.lower()
        all_books = self.inorder()
        matches: list[Book] = []
        for book in all_books:
            if lower_key in book.title.lower():
                matches.append(book)
        return matches

    def inorder(self) -> list[Book]:
        """Duyệt trung thứ tự trả về danh sách sách tăng dần theo book_id."""
        result: list[Book] = []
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

    def _check_balanced(node: BookAVLNode | None) -> int:
        if node is None:
            return 0
        lh = _check_balanced(node.left)
        rh = _check_balanced(node.right)
        assert node.height == 1 + max(lh, rh)
        assert abs(lh - rh) <= 1
        if node.left is not None:
            assert node.left.book.book_id < node.book.book_id
        if node.right is not None:
            assert node.right.book.book_id > node.book.book_id
        return node.height

    # Kiểm thử ReservationQueue
    q = ReservationQueue()
    assert q.is_empty() and len(q) == 0 and q.dequeue() is None
    q.enqueue("R001")
    q.enqueue("R002")
    q.enqueue("R003")
    assert q.to_list() == ["R001", "R002", "R003"]
    assert q.peek() == "R001" and q.position("R002") == 2 and q.position("R999") == 0
    assert q.contains("R003") and not q.contains("R004")

    # Xóa giữa và cuối hàng đợi phải cập nhật đúng con trỏ rear
    assert q.remove("R002") is True
    assert q.to_list() == ["R001", "R003"]
    assert q.remove("R003") is True
    assert q.rear is not None and q.rear.reader_id == "R001"
    q.enqueue("R004")
    assert q.to_list() == ["R001", "R004"]

    # Bản sao clone phải độc lập
    q_clone = q.clone()
    assert q.dequeue() == "R001"
    assert q_clone.to_list() == ["R001", "R004"]
    assert q.dequeue() == "R004"
    assert q.is_empty() and q.rear is None

    # Kiểm thử Book & BookAVLTree với 100 phần tử chèn tăng dần
    tree = BookAVLTree()
    for i in range(1, 101):
        bid = f"B{i:03d}"
        assert tree.insert(Book(bid, f"Sách {i}", f"Tác giả {i}", 2000 + (i % 25), 3))

    assert len(tree) == 100
    _check_balanced(tree.root)
    assert tree.height() <= 1.44 * math.log2(100) + 2

    # Từ chối trùng mã
    assert tree.insert(Book("B050", "Trùng", "Ai đó", 2020, 1)) is False
    assert len(tree) == 100

    # Thứ tự inorder tăng dần
    ordered = tree.inorder()
    assert [b.book_id for b in ordered] == [f"B{i:03d}" for i in range(1, 101)]

    # Tìm kiếm theo mã & theo tên
    found = tree.search("B042")
    assert found is not None and found.title == "Sách 42"
    assert tree.search("B999") is None
    assert len(tree.search_by_title("sách 10")) == 2  # Sách 10 và Sách 100

    # Kiểm thử Book.clone() độc lập với waitlist
    found.waitlist.enqueue("R010")
    snap = found.clone()
    found.title = "Đã sửa"
    found.waitlist.dequeue()
    assert snap.title == "Sách 42" and snap.waitlist.to_list() == ["R010"]

    # Kiểm thử xóa nút lá, 1 con, 2 con (gốc và nút trong)
    for del_id in ["B001", "B064", "B032", "B050", "B100", "B015", "B088"]:
        removed = tree.delete(del_id)
        assert removed is not None and removed.book_id == del_id
        _check_balanced(tree.root)
    assert tree.delete("B999") is None
    assert len(tree) == 93
    rem_ids = [b.book_id for b in tree.inorder()]
    assert all(rem_ids[i] < rem_ids[i + 1] for i in range(len(rem_ids) - 1))

    print("book.py OK")
