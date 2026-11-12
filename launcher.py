# 1. Використання CTk
from customtkinter import *
# 2. Створити клас для вікна
class AgarioLauncher(CTk):
    def __init__(self):
        super().__init__()
        self.geometry("400x400")
        self.title("Launcher")

        self.mainfont = CTkFont('Arial', 32, 'bold')
        self.font = CTkFont('Arial', 20, 'normal')
        
        self.lb = CTkLabel(self, text="Agario Launcher", font=self.mainfont)
        self.lb.pack(pady=5)

        self.name_entry = CTkEntry(self, width=200, height=40, font=self.font, placeholder_text='Enter your name')
        self.name_entry.pack(pady=30)

        self.host_entry = CTkEntry(self, width=200, height=40, font=self.font, placeholder_text='Enter game host')
        self.host_entry.pack()

        self.port_entry = CTkEntry(self, width=200, height=40, font=self.font, placeholder_text='Enter game port')
        self.port_entry.pack(pady=30)

        self.btn = CTkButton(self, fg_color="#36853a", text="Enter game!", font=self.mainfont, width=140, height=45, command=self.save_data)
        self.btn.pack()

        self.name = None
        self.host = None
        self.port = None

# 3. Користувач повинен ввести нікнейм, хост і порт
    def save_data(self):
        self.name = self.name_entry.get().strip()
        self.host = self.host_entry.get().strip()
        self.port = self.port_entry.get().strip()
        self.destroy()
# 4. При настиканні на клавішу - лаунчер вимикається та повертає (return) значення введені корстувачем

