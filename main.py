
import sys
import sqlite3
from PyQt6 import QtCore, QtGui, QtWidgets
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QMessageBox, QLineEdit, QPushButton,
    QTableWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QHeaderView, QTableWidgetItem
)
from PyQt6.QtCore import Qt


class DatabaseManager:
    def __init__(self, db_file='tasks.db'): 
        self.db_file = db_file
        self.conn = None
        self.cursor = None
        self.connect()

    def connect(self):
        try:
            self.conn = sqlite3.connect(self.db_file)
            self.cursor = self.conn.cursor()

            # Не знаю, правильное ли добавление базы данных (сам код добавления точно верный, он из SQliteStudio, но вот как оно здесь - я точно не знаю)
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR (255) NOT NULL UNIQUE,
                progress REAL DEFAULT 0.0
            );''')
            
            self.cursor.execute('''CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER,
                name VARCHAR (255) NOT NULL,
                completed BOOLEAN DEFAULT 0,
                FOREIGN KEY (
                    project_id
                )
                REFERENCES projects (id) ON DELETE SET NULL
            );''')

        except sqlite3.Error as e:
            QMessageBox.critical(None, 'Ошибка БД', f"Не удалось подключиться к базе данных '{self.db_file}': {e}")
            
            
    # Показать проекты
    def get_all_projects(self):
        self.cursor.execute('SELECT id, name FROM projects')
        return self.cursor.fetchall()

    # Добавить проект (здесь работа с БД. Основной функционал реализован в классе TaskManagerApp (здесь - чтобы добавить пунктик в БД. Чтобы вывести в таблицу - это уже дальше))
    def add_project(self, name: str):
        try:
            self.cursor.execute('INSERT INTO projects (name) VALUES (?)', (name, ))
            self.conn.commit()
            return True 
        
        except sqlite3.IntegrityError:
            QMessageBox.warning(None, 'Ошибка', f"Проект с названием '{name}' уже существует.")
            return False
        
        except sqlite3.Error as e:
            QMessageBox.warning(None, 'Ошибка добавления проекта', f'Ошибка: {e}')
            return False

    # Обновить проект
    def update_project(self, project_id: int, new_name: str):
        try:
            self.cursor.execute('UPDATE projects SET name = ? WHERE id = ?', (new_name, project_id))
            self.conn.commit()
            return True
        
        except sqlite3.IntegrityError:
            QMessageBox.warning(None, 'Ошибка', f"Проект с названием '{new_name}' уже существует.")
            return False
        
        except sqlite3.Error as e:
            QMessageBox.warning(None, 'Ошибка обновления проекта', f'Ошибка: {e}')
            return False

    # Удалить проект
    def delete_project(self, project_id: int):
        try:
            self.cursor.execute('DELETE FROM projects WHERE id = ?', (project_id,))
            self.conn.commit()
            return True
        
        except sqlite3.Error as e:
            QMessageBox.warning(None, 'Ошибка удаления проекта', f'Ошибка: {e}')
            return False

    # Для отображения задач для проекта
    def tasks_for_project(self, project_id: int):
        self.cursor.execute(
            'SELECT id, name, completed FROM tasks WHERE project_id = ? ORDER BY completed, name',
            (project_id,)
        )
        return self.cursor.fetchall()

    # Добавить задачу 
    def add_task(self, project_id: int, name: str):
        try:
            self.cursor.execute(
                'INSERT INTO tasks (project_id, name) VALUES (?, ?)',
                (project_id, name)
            )
            self.conn.commit()
            return True
        
        except sqlite3.Error as e:
            QMessageBox.warning(None, 'Ошибка добавления задачи', f'Ошибка: {e}')
            return False

    # Обновить задачу
    def update_task(self, task_id: int, new_name: str):
        try:
            self.cursor.execute('UPDATE tasks SET name = ? WHERE id = ?', (new_name, task_id))
            self.conn.commit()
            return True
        
        except sqlite3.Error as e:
            QMessageBox.warning(None, 'Ошибка обновления задачи', f'Ошибка: {e}')
            return False

    # Удалить задачу
    def delete_task(self, task_id: int):
        try:
            self.cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
            self.conn.commit()
            return True
        
        except sqlite3.Error as e:
            QMessageBox.warning(None, 'Ошибка удаления задачи', f'Ошибка: {e}')
            return False

    # Изменение статуса задачи (работа с бд. Для вывода в таблицу - в классе TaskManagerApp)
    def task_completion(self, task_id: int, current_status: int):
        if current_status == 0:
            new_status = 1 
        else:
            new_status = 0

        try:
            self.cursor.execute('UPDATE tasks SET completed = ? WHERE id = ?', (new_status, task_id))
            self.conn.commit()
            return True
        
        except sqlite3.Error as e:
            QMessageBox.warning(None, 'Ошибка обновления статуса выполнения задачи', f'Ошибка: {e}')
            return False


# Здесь содержится дизайн и основные функции для корректной работы программы
class TaskManagerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Менеджер проектов и задач')
        self.setGeometry(300, 180, 1000, 600)

        self.db = DatabaseManager() 
        self.current_project_id = None
        self.current_project_name = ''

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        self.main_layout = QHBoxLayout(self.central_widget)

        self.setupUi()
        self.load_projects()

    # Дизайн здесь
    def setupUi(self):
        project_panel = QWidget()
        project_layout = QVBoxLayout(project_panel)
        project_layout.addWidget(QLabel("<h2>Проекты</h2>"))

        # Таблица с проектами
        self.tbl_projects = QTableWidget()
        self.tbl_projects.setColumnCount(2)
        self.tbl_projects.setHorizontalHeaderLabels(["ID", "Название"])
        self.tbl_projects.setColumnHidden(0, True)
        self.tbl_projects.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.tbl_projects.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tbl_projects.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tbl_projects.itemSelectionChanged.connect(self.project_selection)
        project_layout.addWidget(self.tbl_projects)

        project_controls = QGridLayout()
        self.txt_project_name = QLineEdit()
        self.txt_project_name.setPlaceholderText("Название проекта")
        
        # Кнопки для проектов
        btn_add_project = QPushButton("Добавить")
        btn_add_project.clicked.connect(self.add_project)
        btn_edit_project = QPushButton("Редактировать")
        btn_edit_project.clicked.connect(self.edit_project)
        btn_delete_project = QPushButton("Удалить")
        btn_delete_project.clicked.connect(self.delete_project)

        project_controls.addWidget(self.txt_project_name, 0, 0, 1, 2)
        project_controls.addWidget(btn_add_project, 1, 0)
        project_controls.addWidget(btn_edit_project, 1, 1)
        project_controls.addWidget(btn_delete_project, 2, 0, 1, 2)
        
        project_layout.addLayout(project_controls)
        self.main_layout.addWidget(project_panel, 1)

        task_panel = QWidget()
        task_layout = QVBoxLayout(task_panel)
        
        # Таблица с задачами
        self.lbl_tasks_header = QLabel("<h2>Задачи (Проект не выбран)</h2>")
        task_layout.addWidget(self.lbl_tasks_header)

        self.tbl_tasks = QTableWidget()
        self.tbl_tasks.setColumnCount(3)
        self.tbl_tasks.setHorizontalHeaderLabels(["ID", "Задача", "Выполнено"])
        self.tbl_tasks.setColumnHidden(0, True)
        self.tbl_tasks.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.tbl_tasks.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tbl_tasks.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        task_layout.addWidget(self.tbl_tasks)

        task_controls = QGridLayout()
        self.txt_task_name = QLineEdit()
        self.txt_task_name.setPlaceholderText("Описание задачи")

        # Кнопки задач
        btn_add_task = QPushButton("Добавить задачу")
        btn_add_task.clicked.connect(self.add_task)
        btn_edit_task = QPushButton("Редактировать задачу")
        btn_edit_task.clicked.connect(self.edit_task)
        btn_delete_task = QPushButton("Удалить задачу")
        btn_delete_task.clicked.connect(self.delete_task)
        btn_toggle_task = QPushButton("Сменить статус (Выполнено/Нет)")
        btn_toggle_task.clicked.connect(self.task_completion)

        # Расположение кнопок (grid)
        task_controls.addWidget(self.txt_task_name, 0, 0, 1, 3)
        task_controls.addWidget(btn_add_task, 1, 0)
        task_controls.addWidget(btn_edit_task, 1, 1)
        task_controls.addWidget(btn_delete_task, 1, 2)
        task_controls.addWidget(btn_toggle_task, 2, 0, 1, 3)
        
        task_layout.addLayout(task_controls)
        self.main_layout.addWidget(task_panel, 2)

    # ДЛя загрузки названий проектов
    def load_projects(self):
        self.tbl_projects.setRowCount(0)
        projects = self.db.get_all_projects()
        # С помощью цикла делаем так, чтобы в таблице отображалась база данных с необходимыми столбиками
        for row, (project_id, name) in enumerate(projects):
            self.tbl_projects.insertRow(row)
            self.tbl_projects.setItem(row, 0, QTableWidgetItem(str(project_id)))
            self.tbl_projects.setItem(row, 1, QTableWidgetItem(name))

    # Функция для отображения названия проектов в правой части экрана (какой проект выбран)
    def project_selection(self):
        selected_rows = self.tbl_projects.selectedItems()

        # Если проект не выбран
        if not selected_rows:
            self.current_project_id = None
            self.current_project_name = ''
            self.lbl_tasks_header.setText("<h2>Задачи (Проект не выбран)</h2>")
            self.tbl_tasks.setRowCount(0)
            return # Чтобы программа при каждой ошибке не вылетала (окно не закрывалось)

        row = selected_rows[0].row()
        self.current_project_id = int(self.tbl_projects.item(row, 0).text())
        self.current_project_name = self.tbl_projects.item(row, 1).text()
        
        # Показывается выбранный проект
        self.lbl_tasks_header.setText(f"<h2>Задачи (Проект: {self.current_project_name})</h2>")
        self.load_tasks()

    # Добавить проект
    def add_project(self):
        name = self.txt_project_name.text()

        # Если название проекта не написано в строчке, то выскакивает окошко, мол, название не введено
        if not name: 
            QMessageBox.warning(self, 'Ошибка', 'Введите название проекта')
            return 
        
        if self.db.add_project(name):
            self.load_projects()

    #Функция для редактирования проекта
    def edit_project(self):
        selected_rows = self.tbl_projects.selectedItems() 
        if not selected_rows:
            QMessageBox.warning(self, 'Ошибка', 'Выберите проект для редактирования')
            return # Чтобы не закрылось окно при каждой ошибке, и чтобы не добавлялось пустых проектов, если вдруг таковые будут. А такие точно будут
        
        project_id = int(self.tbl_projects.item(selected_rows[0].row(), 0).text())
        new_name = self.txt_project_name.text()

        if not new_name:
            QMessageBox.warning(self, 'Ошибка', 'Введите новое название проекта')
            return

        if self.db.update_project(project_id, new_name):
            self.txt_project_name.clear()
            self.load_projects()
        
            if self.current_project_id == project_id:
                 self.current_project_name = new_name
                 self.lbl_tasks_header.setText(f"<h2>Задачи (Проект: {self.current_project_name})</h2>")

    # Функция для удаления проекта
    def delete_project(self):
        selected_rows = self.tbl_projects.selectedItems()

        if not selected_rows:
            QMessageBox.warning(self, 'Ошибка', 'Выберите проект для удаления')
            return
        
        row = selected_rows[0].row()
        project_id = int(self.tbl_projects.item(row, 0).text())
        name = self.tbl_projects.item(row, 1).text()

        okno = QMessageBox.question(self, 'Подтверждение', 
            f"Вы уверены, что хотите удалить проект '{name}' и все связанные задачи?", 
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)

        if okno == QMessageBox.StandardButton.Yes:
            if self.db.delete_project(project_id):
                self.load_projects()
                if self.current_project_id == project_id:
                    self.current_project_id = None
                    self.tbl_tasks.setRowCount(0)
                    self.lbl_tasks_header.setText("<h2>Задачи (Проект не выбран)</h2>")

    # Загрузка задач для каждого проекта
    def load_tasks(self):
        self.tbl_tasks.setRowCount(0)
        if not self.current_project_id:
            return

        tasks = self.db.tasks_for_project(self.current_project_id)

        for row, (task_id, name, completed) in enumerate(tasks):
            self.tbl_tasks.insertRow(row)
            
            # Для изменения статуса выполнения. Есл комплейтед равно единице (то есть True), то поле изменяется на ДА
            if completed == 1:
                status_text = 'ДА'
            else:
                status_text = 'НЕТ'
            
            self.tbl_tasks.setItem(row, 0, QTableWidgetItem(str(task_id)))
            self.tbl_tasks.setItem(row, 1, QTableWidgetItem(name))
            
            status_item = QTableWidgetItem(status_text)
            status_item.setData(Qt.ItemDataRole.UserRole, completed)
            self.tbl_tasks.setItem(row, 2, status_item)

    # Добавить задачу. Если не выбран проект, то выскочит ошибка
    def add_task(self):
        if not self.current_project_id:
            QMessageBox.warning(self, 'Ошибка', 'Сначала выберите проект')
            return
            
        name = self.txt_task_name.text()
    
        if not name:
            QMessageBox.warning(self, 'Ошибка', 'Введите описаaние задачи')
            return
        
        if self.db.add_task(self.current_project_id, name):
            self.txt_task_name.clear()
            self.load_tasks()

    # Редачить задачу
    def edit_task(self):
        if not self.current_project_id:
            QMessageBox.warning(self, 'Ошибка', 'Сначала выберите проект')
            return
            
        selected_rows = self.tbl_tasks.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, 'Ошибка', 'Выберите задачу для редактирования')
            return
        
        task_id = int(self.tbl_tasks.item(selected_rows[0].row(), 0).text())
        new_name = self.txt_task_name.text()

        if not new_name:
            QMessageBox.warning(self, 'Ошибка', 'Введите новое описание задачи')
            return

        if self.db.update_task(task_id, new_name):
            self.txt_task_name.clear()
            self.load_tasks()

    # Удалить задачу
    def delete_task(self):
        if not self.current_project_id:
            QMessageBox.warning(self, 'Ошибка', 'Сначала выберите проект')
            return
            
        selected_rows = self.tbl_tasks.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, 'Ошибка', 'Выберите задачу для удаления')
            return
        
        row = selected_rows[0].row()
        task_id = int(self.tbl_tasks.item(row, 0).text())
        name = self.tbl_tasks.item(row, 1).text()

        okno = QMessageBox.question(self, 'Подтверждение', 
            f"Вы уверены, что хотите удалить задачу '{name}'?", 
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)

        if okno == QMessageBox.StandardButton.Yes:
            if self.db.delete_task(task_id):
                self.load_tasks()

    # Изменить статус
    def task_completion(self):
        if not self.current_project_id:
            QMessageBox.warning(self, 'Ошибка', 'Сначала выберите проект')
            return
            
        selected_rows = self.tbl_tasks.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, 'Ошибка', 'Выберите задачу для смены статуса')
            return
        
        row = selected_rows[0].row()
        task_id = int(self.tbl_tasks.item(row, 0).text())
        
        current_status = self.tbl_tasks.item(row, 2).data(Qt.ItemDataRole.UserRole)

        if self.db.task_completion(task_id, current_status):
            self.load_tasks()


# ОСновной вызов программы
if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = TaskManagerApp()
    window.show()
    sys.exit(app.exec())