import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from auth import authenticate
from data import users, applications, grades, umk_materials, students_status
from permissions import permissions


class VirtualDeanApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Виртуальный деканат")
        self.root.geometry("500x350")
        self.root.resizable(False, False)

        self.current_user = None

        self.build_login_window()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def build_login_window(self):
        self.clear_window()

        title = tk.Label(
            self.root,
            text="Виртуальный деканат",
            font=("Arial", 18, "bold")
        )
        title.pack(pady=20)

        frame = tk.Frame(self.root)
        frame.pack(pady=10)

        tk.Label(frame, text="Логин:", font=("Arial", 12)).grid(row=0, column=0, padx=10, pady=10, sticky="e")
        self.login_entry = tk.Entry(frame, font=("Arial", 12), width=25)
        self.login_entry.grid(row=0, column=1, padx=10, pady=10)

        tk.Label(frame, text="Пароль:", font=("Arial", 12)).grid(row=1, column=0, padx=10, pady=10, sticky="e")
        self.password_entry = tk.Entry(frame, font=("Arial", 12), width=25, show="*")
        self.password_entry.grid(row=1, column=1, padx=10, pady=10)

        login_btn = tk.Button(
            self.root,
            text="Войти",
            font=("Arial", 12),
            width=20,
            command=self.login
        )
        login_btn.pack(pady=15)

        demo_text = (
            "Тестовые логины:\n"
            "abit / 123\n"
            "stud / 123\n"
            "prep / 123\n"
            "dekanat / 123\n"
            "admin / admin"
        )
        tk.Label(self.root, text=demo_text, font=("Arial", 10), justify="left").pack(pady=5)

    def login(self):
        login = self.login_entry.get().strip()
        password = self.password_entry.get().strip()

        user = authenticate(login, password)

        if user:
            self.current_user = user
            self.build_main_menu()
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль")

    def build_main_menu(self):
        self.clear_window()

        role = self.current_user["role"]
        name = self.current_user["name"]

        tk.Label(
            self.root,
            text=f"Здравствуйте, {name}",
            font=("Arial", 16, "bold")
        ).pack(pady=10)

        tk.Label(
            self.root,
            text=f"Роль: {role}",
            font=("Arial", 12)
        ).pack(pady=5)

        tk.Label(
            self.root,
            text="Доступные действия:",
            font=("Arial", 12, "underline")
        ).pack(pady=10)

        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)

        role_actions = permissions.get(role, [])
        for action in role_actions:
            tk.Button(
                btn_frame,
                text=action,
                font=("Arial", 11),
                width=30,
                command=lambda a=action: self.handle_action(a)
            ).pack(pady=5)

        tk.Button(
            self.root,
            text="Выйти из аккаунта",
            font=("Arial", 11),
            width=30,
            command=self.logout
        ).pack(pady=15)

    def logout(self):
        self.current_user = None
        self.build_login_window()

    def handle_action(self, action: str):
        if action == "Подать заявление":
            self.submit_application()
        elif action == "Посмотреть статус заявления":
            self.show_application_status()
        elif action == "Посмотреть оценки":
            self.show_grades()
        elif action == "Посмотреть УМК":
            self.show_umk()
        elif action == "Выставить оценки":
            self.set_grade()
        elif action == "Добавить материал в УМК":
            self.add_umk_material()
        elif action == "Просмотреть студентов":
            self.show_students()
        elif action == "Изменить статус студента":
            self.change_student_status()
        elif action == "Просмотреть пользователей":
            self.show_users()
        elif action == "Просмотреть права ролей":
            self.show_permissions()

    def open_text_window(self, title: str, content: str):
        window = tk.Toplevel(self.root)
        window.title(title)
        window.geometry("600x400")

        text = tk.Text(window, wrap="word", font=("Arial", 11))
        text.pack(expand=True, fill="both", padx=10, pady=10)
        text.insert("1.0", content)
        text.config(state="disabled")

    def submit_application(self):
        program = simpledialog.askstring("Подача заявления", "Введите направление подготовки:")
        if program:
            applications.append({
                "applicant": self.current_user["name"],
                "program": program,
                "status": "подано"
            })
            messagebox.showinfo("Успех", "Заявление успешно подано")

    def show_application_status(self):
        result = []
        for app in applications:
            if app["applicant"] == self.current_user["name"]:
                result.append(
                    f"Абитуриент: {app['applicant']}\n"
                    f"Направление: {app['program']}\n"
                    f"Статус: {app['status']}\n"
                    f"{'-' * 40}"
                )

        if result:
            self.open_text_window("Статус заявлений", "\n".join(result))
        else:
            messagebox.showinfo("Информация", "Заявления не найдены")

    def show_grades(self):
        student_name = self.current_user["name"]
        student_grades = grades.get(student_name)

        if not student_grades:
            messagebox.showinfo("Оценки", "Оценки отсутствуют")
            return

        content = "\n".join([f"{subject}: {grade}" for subject, grade in student_grades.items()])
        self.open_text_window("Оценки", content)

    def show_umk(self):
        if not umk_materials:
            messagebox.showinfo("УМК", "Материалы отсутствуют")
            return

        content = "\n".join([f"- {item}" for item in umk_materials])
        self.open_text_window("УМК", content)

    def set_grade(self):
        student_name = simpledialog.askstring("Выставление оценки", "Введите ФИО студента:")
        if not student_name:
            return

        subject = simpledialog.askstring("Выставление оценки", "Введите дисциплину:")
        if not subject:
            return

        grade = simpledialog.askstring("Выставление оценки", "Введите оценку:")
        if not grade:
            return

        try:
            grade_value = int(grade)
        except ValueError:
            messagebox.showerror("Ошибка", "Оценка должна быть числом")
            return

        if student_name not in grades:
            grades[student_name] = {}

        grades[student_name][subject] = grade_value
        messagebox.showinfo("Успех", "Оценка сохранена")

    def add_umk_material(self):
        material = simpledialog.askstring("Добавление УМК", "Введите название материала:")
        if material:
            umk_materials.append(material)
            messagebox.showinfo("Успех", "Материал добавлен")

    def show_students(self):
        if not students_status:
            messagebox.showinfo("Студенты", "Список студентов пуст")
            return

        content = "\n".join([f"{student}: {status}" for student, status in students_status.items()])
        self.open_text_window("Список студентов", content)

    def change_student_status(self):
        student_name = simpledialog.askstring("Изменение статуса", "Введите ФИО студента:")
        if not student_name:
            return

        new_status = simpledialog.askstring("Изменение статуса", "Введите новый статус:")
        if not new_status:
            return

        students_status[student_name] = new_status
        messagebox.showinfo("Успех", "Статус студента изменён")

    def show_users(self):
        content = []
        for login, data in users.items():
            content.append(
                f"Логин: {login}\n"
                f"Имя: {data['name']}\n"
                f"Роль: {data['role']}\n"
                f"{'-' * 40}"
            )
        self.open_text_window("Пользователи", "\n".join(content))

    def show_permissions(self):
        content = []
        for role, actions in permissions.items():
            content.append(f"{role}:")
            for action in actions:
                content.append(f"  - {action}")
            content.append("-" * 40)
        self.open_text_window("Права ролей", "\n".join(content))