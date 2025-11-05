import sys
import os
import sqlite3
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QTextEdit, QTreeWidget, QTreeWidgetItem,
    QVBoxLayout, QWidget, QMessageBox, QStyleFactory
)
from PyQt6.QtGui import QAction
from PyQt6.QtCore import Qt, QThread, pyqtSignal
import subprocess

DB_NAME = "file_index.db"
INDEX_START_PATH = "C:\\"  # Change this if needed

# ---------- Indexing Functions ----------
def index_files_scandir(start_path):
    file_paths = []
    folder_queue = [start_path]

    while folder_queue:
        current_folder = folder_queue.pop()
        try:
            with os.scandir(current_folder) as entries:
                for entry in entries:
                    if entry.is_file(follow_symlinks=False):
                        file_paths.append(entry.path)
                    elif entry.is_dir(follow_symlinks=False):
                        folder_queue.append(entry.path)
        except (PermissionError, FileNotFoundError):
            pass

    return file_paths

def create_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS files (path TEXT PRIMARY KEY)")
    conn.commit()
    conn.close()

def save_index_to_db(file_paths):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM files")
    c.executemany("INSERT OR IGNORE INTO files (path) VALUES (?)", [(p,) for p in file_paths])
    conn.commit()
    conn.close()

def load_index_from_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT path FROM files")
    paths = [row[0] for row in c.fetchall()]
    conn.close()
    return paths

# ---------- Search Worker Thread ----------
class SearchThread(QThread):
    results_ready = pyqtSignal(list)

    def __init__(self, all_files, query):
        super().__init__()
        self.all_files = all_files
        self.query = query

    def run(self):
        filtered_paths = []
        MAX_RESULTS = 1000
        words = [w.casefold() for w in self.query.strip().split() if w]

        for path in self.all_files:
            filename = os.path.basename(path).casefold()
            if all(word in filename for word in words):
                filtered_paths.append(path)
                if len(filtered_paths) >= MAX_RESULTS:
                    break
        self.results_ready.emit(filtered_paths)

# ---------- Indexing Worker Thread ----------
class IndexingThread(QThread):
    indexing_done = pyqtSignal(list)

    def run(self):
        file_paths = index_files_scandir(INDEX_START_PATH)
        self.indexing_done.emit(file_paths)

# ---------- GUI ----------
class FileSearchApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Everything Clone")
        self.setGeometry(100, 100, 1000, 600)

        self.all_files = []
        self.search_thread = None

        # Menu Bar
        menubar = self.menuBar()
        file_menu = menubar.addMenu("File")

        reindex_action = QAction("Rebuild Index", self)
        reindex_action.triggered.connect(self.rebuild_index)
        file_menu.addAction(reindex_action)

        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Central Widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # --- Search Bar using QTextEdit ---
        self.search_bar = QTextEdit()
        self.search_bar.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.search_bar.setAttribute(Qt.WidgetAttribute.WA_InputMethodEnabled, True)
        self.search_bar.setFixedHeight(30)
        self.search_bar.setHtml('<span style="color: gray;">Type to search...</span>')
        self.search_bar.textChanged.connect(self.start_search)
        self.search_bar.focusInEvent = self.clear_placeholder

        # --- Result Tree ---
        self.result_tree = QTreeWidget()
        self.result_tree.setColumnCount(2)
        self.result_tree.setHeaderLabels(["Filename", "Path"])
        self.result_tree.itemDoubleClicked.connect(self.open_file)

        layout = QVBoxLayout()
        layout.addWidget(self.search_bar)
        layout.addWidget(self.result_tree)

        central_widget.setLayout(layout)

    def clear_placeholder(self, event):
        if "Type to search" in self.search_bar.toHtml():
            self.search_bar.setPlainText("")
        QTextEdit.focusInEvent(self.search_bar, event)

    def showEvent(self, event):
        super().showEvent(event)
        self.load_or_create_index()

    def load_or_create_index(self):
        print("Checking DB existence...")
        create_db()
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM files")
        count = c.fetchone()[0]
        conn.close()
        print(f"DB checked, file count: {count}")
        if count == 0:
            self.index_and_save()
        else:
            self.load_index()

    def index_and_save(self):
        print("Starting indexing thread...")
        self.setWindowTitle("Indexing files... please wait")
        QApplication.processEvents()

        self.indexing_thread = IndexingThread()
        self.indexing_thread.indexing_done.connect(self.on_indexing_done)
        self.indexing_thread.start()

    def on_indexing_done(self, file_paths):
        print(f"Indexing complete: {len(file_paths)} files")
        save_index_to_db(file_paths)
        self.all_files = file_paths
        self.setWindowTitle("Everything Clone")
        self.start_search()

    def load_index(self):
        self.all_files = load_index_from_db()
        self.start_search()

    def start_search(self):
        query = self.search_bar.toPlainText()
        print(f"Starting search: \"{query}\"")

        if self.search_thread and self.search_thread.isRunning():
            self.search_thread.terminate()
            self.search_thread.wait()

        if not query.strip():
            self.result_tree.clear()
            return

        self.search_thread = SearchThread(self.all_files, query)
        self.search_thread.results_ready.connect(self.update_results)
        self.search_thread.start()

    def update_results(self, results):
        print(f"Search results: {len(results)} items")
        self.result_tree.clear()
        for path in results:
            filename = os.path.basename(path)
            parent = os.path.dirname(path)
            item = QTreeWidgetItem([filename, parent])
            self.result_tree.addTopLevelItem(item)

    def rebuild_index(self):
        print("Rebuilding index...")
        reply = QMessageBox.question(
            self, "Confirm", "Rebuild the entire index? This may take time.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.index_and_save()

    def open_file(self, item, column):
        filename = item.text(0)
        path = item.text(1)
        full_path = os.path.join(path, filename)
        print(f"Opening file: {full_path}")

        if os.path.exists(full_path):
            try:
                if sys.platform.startswith('darwin'):
                    subprocess.call(('open', full_path))
                elif os.name == 'nt':
                    os.startfile(full_path)
                elif os.name == 'posix':
                    subprocess.call(('xdg-open', full_path))
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to open file: {e}")
        else:
            QMessageBox.warning(self, "File not found", "This file no longer exists.")

# ---------- Run ----------
if __name__ == "__main__":
    print("App started")
    app = QApplication(sys.argv)
    app.setStyle(QStyleFactory.create("Windows"))  # 스타일 설정 (IME 문제 방지)
    window = FileSearchApp()
    window.show()
    sys.exit(app.exec())
