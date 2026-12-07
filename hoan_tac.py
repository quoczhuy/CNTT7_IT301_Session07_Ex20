"""Danh sách phát có nút Hoàn tác: danh sách liên kết đơn cho các bài, và một nhật ký thao tác do bạn tự thiết kế."""


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class _LogNode:
    """Node trong nhật ký thao tác (danh sách liên kết đôi) để thêm/lấy đầu và bỏ cuối trong O(1)."""

    def __init__(self, action, song_value, position=None, prev_node=None, next_node=None):
        self.action = action          # "add" hoặc "remove"
        self.song_value = song_value  # "MÃ_BÀI - TÊN_BÀI"
        self.position = position      # vị trí (từ 1) khi thao tác là "remove"
        self.prev = prev_node
        self.next = next_node


class UndoablePlaylist:
    def __init__(self, limit=3):
        self.head = None       # bài đầu danh sách phát
        self.tail = None       # bài cuối danh sách phát
        self.size = 0          # số bài
        self.limit = limit     # số thao tác gần nhất còn hoàn tác được
        self._log_head = None  # thao tác gần nhất (đỉnh nhật ký)
        self._log_tail = None  # thao tác cũ nhất (đáy nhật ký)
        self._log_size = 0     # số thao tác đang lưu trong nhật ký

    def _find_code(self, clean_code):
        """Kiểm tra mã bài đã có trong danh sách phát chưa."""
        current = self.head
        while current is not None:
            if current.value.split(" - ", 1)[0] == clean_code:
                return True
            current = current.next
        return False

    def _push_log(self, action, song_value, position=None):
        """Ghi thao tác mới vào đầu nhật ký; nếu vượt limit thì bỏ thao tác cũ nhất ở cuối."""
        if self.limit <= 0:
            return
        new_log = _LogNode(action, song_value, position, prev_node=None, next_node=self._log_head)
        if self._log_head is not None:
            self._log_head.prev = new_log
        else:
            self._log_tail = new_log
        self._log_head = new_log
        self._log_size += 1

        if self._log_size > self.limit:
            oldest = self._log_tail
            self._log_tail = oldest.prev
            if self._log_tail is not None:
                self._log_tail.next = None
            else:
                self._log_head = None
            self._log_size -= 1

    def _pop_log(self):
        """Lấy và gỡ thao tác gần nhất ở đầu nhật ký."""
        if self._log_head is None:
            return None
        top = self._log_head
        self._log_head = top.next
        if self._log_head is not None:
            self._log_head.prev = None
        else:
            self._log_tail = None
        self._log_size -= 1
        return top

    def _remove_last(self):
        """Gỡ node cuối cùng của danh sách phát (dùng khi hoàn tác thêm)."""
        if self.size == 1:
            self.head = None
            self.tail = None
            self.size = 0
            return
        current = self.head
        while current.next is not self.tail:
            current = current.next
        current.next = None
        self.tail = current
        self.size -= 1

    def _insert_at(self, position, song_value):
        """Chèn bài vào đúng vị trí (tính từ 1), cập nhật head, tail, size."""
        new_node = Node(song_value)
        if position == 1:
            new_node.next = self.head
            self.head = new_node
            if self.tail is None:
                self.tail = new_node
        else:
            prev_node = self.head
            for _ in range(position - 2):
                prev_node = prev_node.next
            new_node.next = prev_node.next
            prev_node.next = new_node
            if new_node.next is None:
                self.tail = new_node
        self.size += 1

    def add_song(self, code, title):
        """Thêm một bài vào cuối danh sách phát. Trả về thông báo (xem đề, mục 2.1)."""
        clean_code = code.strip().upper()
        clean_title = title.strip()
        if self._find_code(clean_code):
            return f"Bài {clean_code} đã có trong danh sách phát."

        song_value = f"{clean_code} - {clean_title}"
        new_node = Node(song_value)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1

        self._push_log("add", song_value)
        return f"Đã thêm: {song_value}"

    def remove_song(self, code):
        """Bỏ bài có mã code. Trả về thông báo (xem đề, mục 2.2)."""
        clean_code = code.strip().upper()
        prev_node = None
        current = self.head
        position = 1

        while current is not None:
            if current.value.split(" - ", 1)[0] == clean_code:
                if prev_node is None:
                    self.head = current.next
                else:
                    prev_node.next = current.next
                if current is self.tail:
                    self.tail = prev_node
                self.size -= 1

                self._push_log("remove", current.value, position)
                return f"Đã bỏ: {current.value}"
            prev_node = current
            current = current.next
            position += 1

        return f"Không tìm thấy bài {clean_code} trong danh sách phát."

    def undo(self):
        """Hoàn tác thao tác gần nhất còn trong nhật ký. Trả về thông báo (xem đề, mục 2.3)."""
        entry = self._pop_log()
        if entry is None:
            return "Không còn thao tác nào để hoàn tác."

        if entry.action == "add":
            self._remove_last()
            return f"Đã hoàn tác thêm: {entry.song_value}"

        self._insert_at(entry.position, entry.song_value)
        return f"Đã hoàn tác bỏ: {entry.song_value} (về vị trí {entry.position})"

    def to_lines(self):
        """Trả về list các dòng hiển thị danh sách phát (xem đề, mục 2.4)."""
        if self.head is None:
            return ["Danh sách phát đang trống."]

        lines = []
        current = self.head
        index = 1
        while current is not None:
            lines.append(f"{index}. {current.value}")
            current = current.next
            index += 1
        return lines


if __name__ == "__main__":
    playlist = UndoablePlaylist(limit=3)
    print(playlist.undo())
    print(playlist.add_song("ZM001", "Bình minh trên phố"))
    print(playlist.add_song("  zm002 ", " Mưa đêm "))
    print(playlist.add_song("ZM003", "Đường về nhà"))
    print(playlist.add_song("zm001", "Bình minh trên phố"))
    print(playlist.remove_song("ZM999"))
    print(playlist.remove_song("zm001"))
    print(playlist.undo())
    for line in playlist.to_lines():
        print(line)
    print(playlist.undo())
    print(playlist.add_song("ZM004", "Phố cũ"))
    print(playlist.remove_song("ZM004"))
    print(playlist.undo())
    print(playlist.undo())
    print(playlist.undo())
    print(playlist.undo())
    for line in playlist.to_lines():
        print(line)
    print("Số bài:", playlist.size, "| bài cuối:", playlist.tail.value)
