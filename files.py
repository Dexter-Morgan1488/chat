import threading
import base64  # Додано для роботи з зображеннями
import io  # Додано для роботи з бінарними даними
import os  # Додано для роботи з шляхами файлів
import mimetypes  # Додано для визначення типів файлів
from socket import *
from customtkinter import *
from tkinter import filedialog  # Додано для вибору файлів
from PIL import Image  # Додано для роботи з зображеннями

class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry('400x300')
        self.label = None
        self.entry = None

        self.menu_frame = CTkFrame(self, fg_color='light blue', width=30, height=300)
        self.menu_frame.pack_propagate(False)
        self.menu_frame.place(x=0, y=0)
        self.is_show_menu = False
        self.speed_animate_menu = -5
        #кнопка
        self.btn = CTkButton(self, text='▶️', command=self.toggle_show_menu, width=30)
        self.btn.place(x=0, y=0)
        # тема вікна
        self.label_theme = CTkOptionMenu(self.menu_frame, values=['Темна', 'Світла'], command=self.change_theme)
        self.label_theme.pack(side='bottom', pady=20)
        self.theme = None

        self.chat_field = CTkScrollableFrame(self)
        self.chat_field.place(x=0, y=0)


        self.message_input = CTkEntry(self, placeholder_text='Введіть повідомлення:')
        self.message_input.place(x=0, y=250)
        self.send_button = CTkButton(self, text='▶', width=40, height=30, command = self.send_message)
        self.send_button.place(x=200, y=250)
        self.open_img_button = CTkButton(self, text='📷', width=40, height=30, command=self.open_image)
        self.open_img_button.place(x=0, y=0)  # Точні координати будуть оновлені в функції adaptive_ui
        
        # Додана нова кнопка для відправки файлів різних типів
        self.open_file_button = CTkButton(self, text='📎', width=40, height=30, command=self.open_file)
        self.open_file_button.place(x=0, y=0)  # Точні координати будуть оновлені в функції adaptive_ui
        
        self.username = 'Користувач'

        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect(('localhost', 8080))
            hello = f"TEXT@{self.username}@[SYSTEM] {self.username} приєднався(лась) до чату!\n"
            self.sock.send(hello.encode('utf-8'))
            threading.Thread(target=self.recv_message, daemon=True).start()
        except Exception as e:
            self.add_message(f"Не вдалося підключитися до сервера: {e}")

        self.adaptive_ui()

    def toggle_show_menu(self):
        if self.is_show_menu:
            self.is_show_menu = False
            self.speed_animate_menu *= -1
            self.btn.configure(text='▶️')
            self.show_menu()
        else:
            self.is_show_menu = True
            self.speed_animate_menu *= -1
            self.btn.configure(text='◀️')
            self.show_menu()
            # setting menu widgets
            self.label = CTkLabel(self.menu_frame, text='Імʼя')
            self.label.pack(pady=30)
            self.entry = CTkEntry(self.menu_frame)
            self.entry.pack()
            self.save_btn = CTkButton(self.menu_frame, text='Зберегти', command=self.save_username)
            self.save_btn.pack(pady=10)
    def save_username(self):
        if self.entry and self.entry.get().strip():
            self.username = self.entry.get().strip()
            self.add_message(f"Ваше ім'я змінено на: {self.username}")

    def show_menu(self):
        self.menu_frame.configure(width=self.menu_frame.winfo_width() + self.speed_animate_menu)
        if not self.menu_frame.winfo_width() >= 200 and self.is_show_menu:
            self.after(10, self.show_menu)
        elif self.menu_frame.winfo_width() >= 40 and not self.is_show_menu:
            self.after(10, self.show_menu)
            if hasattr(self, 'label') and self.label:
                self.label.destroy()
            if hasattr(self, 'entry') and self.entry:
                self.entry.destroy()
            if hasattr(self, 'save_btn') and self.save_btn:
                self.save_btn.destroy()

    def change_theme(self, value):
        if value == 'Темна':
            set_appearance_mode('dark')
            self.menu_frame.configure(fg_color='dodger blue')
        else:
            set_appearance_mode('light')
            self.menu_frame.configure(fg_color='light blue')

    def adaptive_ui(self):
        self.menu_frame.configure(height=self.winfo_height())
        self.chat_field.place(x=self.menu_frame.winfo_width())
        self.chat_field.configure(width=self.winfo_width() - self.menu_frame.winfo_width() - 20,
                                  height=self.winfo_height() - 40)
        
        # Оновлені координати кнопки відправки повідомлення
        self.send_button.place(x=self.winfo_width() - 150, y=self.winfo_height() - 40)
        
        # Оновлені координати кнопки відправки зображення
        self.open_img_button.place(x=self.winfo_width() - 100, y=self.winfo_height() - 40)
        
        # Координати нової кнопки відправки файлів
        self.open_file_button.place(x=self.winfo_width() - 50, y=self.winfo_height() - 40)
        
        self.message_input.place(x=self.menu_frame.winfo_width(), y=self.send_button.winfo_y())
        self.message_input.configure(
            width=self.winfo_width() - self.menu_frame.winfo_width() - 160)  # Змінений розмір для додаткової кнопки

        self.after(50, self.adaptive_ui)

    def add_message(self, message, img=None):
        message_frame = CTkFrame(self.chat_field, fg_color='grey')
        message_frame.pack(pady=5, anchor='w')
        wrapleng_size = self.winfo_width() - self.menu_frame.winfo_width() - 40

        if not img:
            CTkLabel(message_frame, text=message, wraplength=wrapleng_size,
                     text_color='white', justify='left').pack(padx=10, pady=5)
        else:
            CTkLabel(message_frame, text=message, wraplength=wrapleng_size,
                     text_color='white', image=img, compound='top',
                     justify='left').pack(padx=10, pady=5)

    def send_message(self):
        message = self.message_input.get()
        if message:
            data = f"TEXT@{self.username}@{message}\n"
            try:
                self.sock.sendall(data.encode())
                self.add_message(f"{self.username}: {message}")
            except Exception as e:
                self.add_message(f"Помилка надсилання: {e}")
        self.message_input.delete(0, END)

    def recv_message(self):
        buffer = ""
        while True:
            try:
                chunk = self.sock.recv(4096)
                if not chunk:
                    # Підключення закрито
                    self.add_message("[SYSTEM] Підключення до сервера втрачено")
                    break
                buffer += chunk.decode('utf-8', errors='ignore')  # Додано параметр errors='ignore'

                # Обробка отриманих даних
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    self.handle_line(line.strip())
            except Exception as e:
                self.add_message(f"[SYSTEM] Помилка отримання: {e}")
                break
        # Закриття з'єднання
        self.sock.close()


    def handle_line(self, line):
        if not line:
            return
        parts = line.split("@", 3)
        if len(parts) < 2:
            self.add_message(line)
            return

        msg_type = parts[0]

        if msg_type == "TEXT":
            if len(parts) >= 3:
                author = parts[1]
                message = parts[2]
                # Перевіряємо чи це не наше власне повідомлення
                if author != self.username:
                    self.add_message(f"{author}: {message}")
        elif msg_type == "IMAGE":
            if len(parts) >= 4:
                author = parts[1]
                filename = parts[2]
                b64_img = parts[3]
                try:
                    img_data = base64.b64decode(b64_img)
                    pil_img = Image.open(io.BytesIO(img_data))
                    ctk_img = CTkImage(pil_img, size=(300, 300))
                    self.add_message(f"{author} надіслав(ла) зображення: {filename}", img=ctk_img)
                except Exception as e:
                    self.add_message(f"Помилка відображення зображення: {e}")
        # Додана обробка файлів різних типів
        elif msg_type == "FILE":
            if len(parts) >= 4:
                author = parts[1]
                filename = parts[2]
                file_info = parts[3].split("#", 2)  # Розділяємо інформацію про файл
                if len(file_info) >= 2:
                    file_type = file_info[0]
                    file_data = file_info[1]
                    
                    # Відображення інформації про отриманий файл
                    file_icon = self.get_file_icon(file_type)
                    self.add_message(f"{author} надіслав(ла) файл: {filename} ({file_type})", img=file_icon)
                    
                    # Додаємо кнопку для збереження файлу
                    save_frame = CTkFrame(self.chat_field, fg_color='grey')
                    save_frame.pack(pady=2, anchor='w')
                    CTkButton(save_frame, text="Зберегти файл", 
                              command=lambda data=file_data, fname=filename: self.save_received_file(data, fname)).pack(padx=10, pady=5)
                else:
                    self.add_message(f"Отримано неправильний формат файлу від {author}")
        else:
            self.add_message(line)

    # Нова функція для отримання іконки відповідно до типу файлу
    def get_file_icon(self, file_type):
        # Базова іконка для всіх файлів, можна розширити для різних типів
        icon_text = "📄"
        
        # Визначення спеціальних іконок для деяких популярних типів файлів
        if file_type.startswith("audio/"):
            icon_text = "🔊"
        elif file_type.startswith("video/"):
            icon_text = "🎬"
        elif file_type.startswith("application/pdf"):
            icon_text = "📑"
        elif file_type.startswith("application/msword") or file_type.startswith("application/vnd.openxmlformats-officedocument.wordprocessingml"):
            icon_text = "📝"
        elif file_type.startswith("application/vnd.ms-excel") or file_type.startswith("application/vnd.openxmlformats-officedocument.spreadsheetml"):
            icon_text = "📊"
        
        # Створюємо простий текстовий елемент замість зображення
        label = CTkLabel(self, text=icon_text, font=("Arial", 48))
        
        # Отримуємо зображення з лейбла (це просто імітація, для справжньої іконки потрібно використовувати зображення)
        icon = CTkImage(light_image=None, dark_image=None, size=(50, 50))
        
        return icon  # Повертаємо базову іконку

    # Нова функція для збереження отриманого файлу
    def save_received_file(self, file_data, filename):
        try:
            # Вибір місця для збереження файлу
            save_path = filedialog.asksaveasfilename(
                defaultextension=os.path.splitext(filename)[1],
                initialfile=filename,
                filetypes=[("Всі файли", "*.*")])
            
            if save_path:
                # Декодуємо та зберігаємо файл
                decoded_data = base64.b64decode(file_data)
                with open(save_path, 'wb') as file:
                    file.write(decoded_data)
                self.add_message(f"Файл успішно збережено як {os.path.basename(save_path)}")
        except Exception as e:
            self.add_message(f"Помилка під час збереження файлу: {e}")

    def open_image(self):
        file_name = filedialog.askopenfilename(
            filetypes=[("Зображення", "*.jpg *.jpeg *.png *.gif *.bmp")])  # Додано фільтр типів файлів
        if not file_name:
            return
        try:
            # Відкриття та масштабування зображення перед відправкою
            pil_img = Image.open(file_name)
            # Обмежуємо максимальний розмір для відправки
            max_size = (800, 800)
            pil_img.thumbnail(max_size, Image.Resampling.LANCZOS)

            # Збереження у буфер для отримання даних
            img_buffer = io.BytesIO()
            pil_img.save(img_buffer, format=pil_img.format if pil_img.format else 'PNG')
            img_buffer.seek(0)
            raw = img_buffer.read()

            b64_data = base64.b64encode(raw).decode()
            short_name = os.path.basename(file_name)
            data = f"IMAGE@{self.username}@{short_name}@{b64_data}\n"
            self.sock.sendall(data.encode())

            # Створюємо зображення для відображення в інтерфейсі
            ctk_img = CTkImage(pil_img, size=(300, 300))
            self.add_message(f"{self.username} надіслав(ла) зображення: {short_name}", img=ctk_img)
        except Exception as e:
            self.add_message(f"Не вдалося надіслати зображення: {e}")

    # Нова функція для відправки файлів різних типів
    def open_file(self):
        # Вікно вибору файлу з розширеними типами файлів
        file_name = filedialog.askopenfilename(
            filetypes=[
                ("Всі файли", "*.*"),
                ("Документи", "*.pdf *.doc *.docx *.txt *.rtf *.odt"),
                ("Аудіо", "*.mp3 *.wav *.ogg *.flac *.aac"),
                ("Відео", "*.mp4 *.avi *.mkv *.mov *.wmv"),
                ("Архіви", "*.zip *.rar *.7z *.tar *.gz"),
                ("Таблиці", "*.xls *.xlsx *.csv")
            ])
        
        if not file_name:
            return
        
        try:
            # Отримуємо MIME тип файлу
            file_type, _ = mimetypes.guess_type(file_name)
            if file_type is None:
                file_type = "application/octet-stream"  # Базовий тип для невизначених файлів
            
            # Обмеження розміру файлу (10MB)
            max_file_size = 10 * 1024 * 1024  # 10MB в байтах
            file_size = os.path.getsize(file_name)
            
            if file_size > max_file_size:
                self.add_message(f"Файл занадто великий. Максимальний розмір: 10MB")
                return
            
            # Читаємо файл і кодуємо його в base64
            with open(file_name, 'rb') as file:
                raw = file.read()
            
            b64_data = base64.b64encode(raw).decode()
            short_name = os.path.basename(file_name)
            
            # Формуємо повідомлення з типом файлу та даними
            # Використовуємо формат FILE@користувач@ім'я_файлу@тип_файлу#дані_файлу
            data = f"FILE@{self.username}@{short_name}@{file_type}#{b64_data}\n"
            self.sock.sendall(data.encode())
            
            # Відображаємо повідомлення про відправку
            self.add_message(f"{self.username} надіслав(ла) файл: {short_name} ({file_type})")
            
        except Exception as e:
            self.add_message(f"Не вдалося надіслати файл: {e}")

win = MainWindow()
win.mainloop()
