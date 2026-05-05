import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os

class TrainingPlanner:
    def __init__(self, root):
        self.root = root
        self.root.title("Training Planner")
        self.root.geometry("600x500")

        # Поля ввода
        tk.Label(root, text="Дата (ДД.ММ.ГГГГ):").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.date_entry = tk.Entry(root)
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(root, text="Тип тренировки:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.type_entry = ttk.Combobox(root, values=["Кардио", "Силовая", "Йога", "Растяжка", "Функциональная"])
        self.type_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(root, text="Длительность (мин):").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.duration_entry = tk.Entry(root)
        self.duration_entry.grid(row=2, column=1, padx=5, pady=5)

        tk.Button(root, text="Добавить", command=self.add_training).grid(row=3, column=0, columnspan=2, pady=10)

        # Таблица
        columns = ("Дата", "Тип", "Длительность")
        self.tree = ttk.Treeview(root, columns=columns, show="headings", height=10)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        self.tree.grid(row=4, column=0, columnspan=2, padx=5, pady=5)

        # Фильтры
        filter_frame = tk.Frame(root)
        filter_frame.grid(row=5, column=0, columnspan=2, pady=10)

        tk.Label(filter_frame, text="Тип:").pack(side=tk.LEFT, padx=5)
        self.filter_type = ttk.Combobox(filter_frame, values=["Все", "Кардио", "Силовая", "Йога", "Растяжка", "Функциональная"], width=12)
        self.filter_type.set("Все")
        self.filter_type.pack(side=tk.LEFT, padx=5)

        tk.Label(filter_frame, text="Дата:").pack(side=tk.LEFT, padx=5)
        self.filter_date = tk.Entry(filter_frame, width=12)
        self.filter_date.pack(side=tk.LEFT, padx=5)

        tk.Button(filter_frame, text="Фильтр", command=self.apply_filter).pack(side=tk.LEFT, padx=5)
        tk.Button(filter_frame, text="Сброс", command=self.reset_filter).pack(side=tk.LEFT, padx=5)

        
        self.load_data()

    def validate_input(self, date_str, duration_str):
        try:
            datetime.strptime(date_str, "%d.%m.%Y")
        except ValueError:
            messagebox.showerror("Ошибка", "Неверная дата")
            return False
        try:
            if float(duration_str) <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Длительность > 0")
            return False
        return True

    def add_training(self):
        date = self.date_entry.get().strip()
        t_type = self.type_entry.get().strip()
        duration = self.duration_entry.get().strip()

        if not all([date, t_type, duration]):
            messagebox.showerror("Ошибка", "Заполните все поля")
            return
        if not self.validate_input(date, duration):
            return

        self.tree.insert("", "end", values=(date, t_type, duration))
        self.save_data()
        self.date_entry.delete(0, tk.END)
        self.duration_entry.delete(0, tk.END)
        self.type_entry.set("")

    def save_data(self):
        data = [self.tree.item(item)["values"] for item in self.tree.get_children()]
        with open("trainings.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_data(self):
        if os.path.exists("trainings.json"):
            try:
                with open("trainings.json", "r", encoding="utf-8") as f:
                    for item in json.load(f):
                        self.tree.insert("", "end", values=item)
            except:
                pass  # Игнорируем ошибки при загрузке

    def apply_filter(self):
        f_type = self.filter_type.get()
        f_date = self.filter_date.get().strip()
        
        for item in self.tree.get_children():
            values = self.tree.item(item)["values"]
            show = True
            
            if f_type != "Все" and values[1] != f_type:
                show = False
            if f_date and values[0] != f_date:
                show = False
                
            self.tree.item(item, tags=() if show else ("hidden",))
        
        self.tree.tag_configure("hidden", foreground="gray")

    def reset_filter(self):
        self.filter_type.set("Все")
        self.filter_date.delete(0, tk.END)
        for item in self.tree.get_children():
            self.tree.item(item, tags=())

if __name__ == "__main__":
    root = tk.Tk()
    TrainingPlanner(root)
    root.mainloop()

