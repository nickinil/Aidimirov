import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

DATA_FILE = "books.json"


class BookTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Book Tracker (Прочитанные книги)")
        self.root.geometry("850x600")

        self.books = []  # список книг (словарей)

        # --- Фрейм ввода ---
        input_frame = ttk.LabelFrame(root, text="Новая книга", padding=10)
        input_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

        ttk.Label(input_frame, text="Название:").grid(row=0, column=0, sticky="w")
        self.title_entry = ttk.Entry(input_frame, width=35)
        self.title_entry.grid(row=0, column=1, padx=5, pady=2, sticky="w")

        ttk.Label(input_frame, text="Автор:").grid(row=1, column=0, sticky="w")
        self.author_entry = ttk.Entry(input_frame, width=35)
        self.author_entry.grid(row=1, column=1, padx=5, pady=2, sticky="w")

        ttk.Label(input_frame, text="Жанр:").grid(row=2, column=0, sticky="w")
        self.genre_entry = ttk.Entry(input_frame, width=25)
        self.genre_entry.grid(row=2, column=1, padx=5, pady=2, sticky="w")

        ttk.Label(input_frame, text="Кол-во страниц:").grid(row=3, column=0, sticky="w")
        self.pages_entry = ttk.Entry(input_frame, width=10)
        self.pages_entry.grid(row=3, column=1, padx=5, pady=2, sticky="w")

        ttk.Button(input_frame, text="Добавить книгу", command=self.add_book).grid(
            row=4, column=0, columnspan=2, pady=10
        )

        # --- Таблица ---
        table_frame = ttk.LabelFrame(root, text="Список прочитанных книг", padding=10)
        table_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")

        columns = ("title", "author", "genre", "pages")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        self.tree.heading("title", text="Название")
        self.tree.heading("author", text="Автор")
        self.tree.heading("genre", text="Жанр")
        self.tree.heading("pages", text="Страниц")
        self.tree.column("title", width=250)
        self.tree.column("author", width=200)
        self.tree.column("genre", width=150)
        self.tree.column("pages", width=100)
        self.tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # --- Фильтры ---
        filter_frame = ttk.LabelFrame(root, text="Фильтры", padding=10)
        filter_frame.grid(row=2, column=0, padx=10, pady=10, sticky="ew")

        ttk.Label(filter_frame, text="Жанр (содержит):").grid(row=0, column=0, sticky="w")
        self.filter_genre = ttk.Entry(filter_frame, width=15)
        self.filter_genre.grid(row=0, column=1, padx=5)

        ttk.Label(filter_frame, text="Страниц больше:").grid(row=0, column=2, padx=(20, 5))
        self.filter_pages = ttk.Entry(filter_frame, width=8)
        self.filter_pages.grid(row=0, column=3)

        ttk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter).grid(
            row=0, column=4, padx=15
        )
        ttk.Button(filter_frame, text="Сбросить фильтр", command=self.load_books_to_tree).grid(
            row=0, column=5, padx=5
        )

        # --- Кнопки управления данными ---
        ctrl_frame = ttk.Frame(root)
        ctrl_frame.grid(row=3, column=0, pady=10)

        ttk.Button(ctrl_frame, text="Сохранить в JSON", command=self.save_to_json).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(ctrl_frame, text="Загрузить из JSON", command=self.load_from_json).pack(
            side=tk.LEFT, padx=5
        )

        # Растяжение
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        self.load_from_json()

    def add_book(self):
        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()
        genre = self.genre_entry.get().strip()
        pages_str = self.pages_entry.get().strip()

        # Проверка на пустоту
        if not title:
            messagebox.showerror("Ошибка", "Название книги не может быть пустым")
            return
        if not author:
            messagebox.showerror("Ошибка", "Имя автора не может быть пустым")
            return
        if not genre:
            messagebox.showerror("Ошибка", "Жанр не может быть пустым")
            return

        # Проверка количества страниц
        if not pages_str.isdigit():
            messagebox.showerror("Ошибка", "Количество страниц должно быть целым положительным числом")
            return
        pages = int(pages_str)
        if pages <= 0:
            messagebox.showerror("Ошибка", "Количество страниц должно быть больше нуля")
            return

        book = {
            "title": title,
            "author": author,
            "genre": genre,
            "pages": pages
        }

        self.books.append(book)
        self.tree.insert("", tk.END, values=(title, author, genre, pages))

        # Очистка полей
        self.title_entry.delete(0, tk.END)
        self.author_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        self.pages_entry.delete(0, tk.END)

        messagebox.showinfo("Успех", "Книга добавлена")

    def save_to_json(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.books, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("Сохранение", f"Данные сохранены в {DATA_FILE}")
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", str(e))

    def load_from_json(self):
        if not os.path.exists(DATA_FILE):
            return
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                self.books = json.load(f)
            self.load_books_to_tree()
        except Exception as e:
            messagebox.showerror("Ошибка загрузки", str(e))

    def load_books_to_tree(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for b in self.books:
            self.tree.insert("", tk.END, values=(
                b["title"], b["author"], b["genre"], b["pages"]
            ))

    def apply_filter(self):
        genre_text = self.filter_genre.get().strip().lower()
        pages_min_str = self.filter_pages.get().strip()

        # Парсинг минимального количества страниц
        pages_min = None
        if pages_min_str:
            if not pages_min_str.isdigit():
                messagebox.showerror("Ошибка", "Число страниц для фильтра должно быть целым положительным")
                return
            pages_min = int(pages_min_str)

        filtered = []
        for b in self.books:
            # Фильтр по жанру (подстрока без учёта регистра)
            if genre_text and genre_text not in b["genre"].lower():
                continue
            # Фильтр по страницам (строго больше, если задано)
            if pages_min is not None and b["pages"] <= pages_min:
                continue
            filtered.append(b)

        for row in self.tree.get_children():
            self.tree.delete(row)
        for b in filtered:
            self.tree.insert("", tk.END, values=(
                b["title"], b["author"], b["genre"], b["pages"]
            ))


if __name__ == "__main__":
    root = tk.Tk()
    app = BookTracker(root)
    root.mainloop()