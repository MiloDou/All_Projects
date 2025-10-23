
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import subprocess
import os
import sys
import webbrowser
from PIL import Image

# Configuración del tema elegante azul y dorado
class ElegantTheme:
    # Paleta de colores azul elegante con toques dorados
    COLORS = {
        'primary_blue': '#1e3a5f',      # Azul profundo principal
        'secondary_blue': '#2d5aa0',     # Azul medio
        'light_blue': '#4a90e2',        # Azul claro
        'accent_gold': '#d4af37',       # Oro elegante
        'light_gold': '#f4d03f',        # Oro claro
        'dark_gold': '#b8860b',         # Oro oscuro
        'background': '#f8f9fa',        # Fondo claro
        'card_bg': '#ffffff',           # Fondo de tarjetas
        'text_primary': '#2c3e50',      # Texto principal
        'text_secondary': '#7f8c8d',    # Texto secundario
        'hover': '#85c1e9',             # Color hover
        'shadow': '#bdc3c7'             # Sombra sutil
    }
    
    # Configuraciones de estilo
    FONTS = {
        'title': ('Segoe UI', 36, 'bold'),
        'subtitle': ('Segoe UI', 20, 'normal'),
        'card_title': ('Segoe UI', 20, 'bold'),
        'card_desc': ('Segoe UI', 14, 'normal'),
        'button': ('Segoe UI', 16, 'bold')
    }

class ProjectCard(ctk.CTkFrame):
    """Tarjeta elegante para cada proyecto"""
    
    def __init__(self, parent, title, description, command, icon_text="🔬", is_url=False, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.command = command
        self.title_text = title
        self.is_url = is_url
        
        # Configurar la tarjeta
        self.configure(
            fg_color=ElegantTheme.COLORS['card_bg'],
            border_color=ElegantTheme.COLORS['light_blue'],
            border_width=2,
            corner_radius=15
        )
        
        # Frame para contenido
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Icono del proyecto
        self.icon_label = ctk.CTkLabel(
            self.content_frame,
            text=icon_text,
            font=('Segoe UI', 48),
            text_color=ElegantTheme.COLORS['accent_gold']
        )
        self.icon_label.pack(pady=(0, 15))
        
        # Título del proyecto
        self.title_label = ctk.CTkLabel(
            self.content_frame,
            text=title,
            font=ElegantTheme.FONTS['card_title'],
            text_color=ElegantTheme.COLORS['primary_blue']
        )
        self.title_label.pack(pady=(0, 8))
        
        # Descripción
        self.desc_label = ctk.CTkLabel(
            self.content_frame,
            text=description,
            font=ElegantTheme.FONTS['card_desc'],
            text_color=ElegantTheme.COLORS['text_secondary'],
            wraplength=240,
            justify="center"
        )
        self.desc_label.pack(pady=(0, 15))
        
        # Botón de acceso
        button_text = "🌐 Abrir en Web" if self.is_url else "🚀 Abrir Proyecto"
        self.launch_button = ctk.CTkButton(
            self.content_frame,
            text=button_text,
            font=ElegantTheme.FONTS['button'],
            fg_color=ElegantTheme.COLORS['accent_gold'],
            hover_color=ElegantTheme.COLORS['dark_gold'],
            text_color=ElegantTheme.COLORS['primary_blue'],
            corner_radius=10,
            height=40,
            command=self.launch_project
        )
        self.launch_button.pack(pady=(0, 5))
        
        # Efectos hover
        self.bind_hover_effects()
    
    def bind_hover_effects(self):
        """Efectos visuales al pasar el mouse"""
        def on_enter(e):
            self.configure(border_color=ElegantTheme.COLORS['accent_gold'])
            self.configure(fg_color="#f8f9ff")
        
        def on_leave(e):
            self.configure(border_color=ElegantTheme.COLORS['light_blue'])
            self.configure(fg_color=ElegantTheme.COLORS['card_bg'])
        
        self.bind("<Enter>", on_enter)
        self.bind("<Leave>", on_leave)
    
    def launch_project(self):
        """Ejecutar el proyecto"""
        try:
            if self.is_url:
                # Abrir URL en el navegador web
                webbrowser.open(self.command)
                messagebox.showinfo(
                    "Proyecto Iniciado",
                    f"🌐 {self.title_text} se está abriendo en tu navegador web."
                )
            else:
                # Ejecutar proyecto local
                subprocess.Popen([sys.executable] + self.command, 
                               cwd=os.path.dirname(self.command[0]) if self.command else None)
                
                # Mostrar mensaje de confirmación
                messagebox.showinfo(
                    "Proyecto Iniciado",
                    f"✅ {self.title_text} se está ejecutando en una nueva ventana."
                )
        except Exception as e:
            messagebox.showerror(
                "Error al iniciar",
                f"❌ No se pudo iniciar {self.title_text}:\n{str(e)}"
            )

class MainLauncher(ctk.CTk):
    """Ventana principal elegante para conectar todos los proyectos"""
    
    def __init__(self):
        super().__init__()
        
        # Configuración de la ventana
        self.title("Proyectos de Lenguajes y Autómatas 2025")
        self.configure(fg_color=ElegantTheme.COLORS['background'])
        
        # Configurar apariencia
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
        # Maximizar ventana (pantalla completa)
        self.state('zoomed')  # Para Windows
        # Configurar el layout
        self.setup_ui()
        
        # Configurar proyectos
        self.setup_projects()
    
    def center_window(self):
        """Centrar la ventana en la pantalla"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
    
    def setup_ui(self):
        """Configurar la interfaz de usuario"""
        
        # Header elegante con gradiente simulado
        self.header_frame = ctk.CTkFrame(
            self,
            fg_color=ElegantTheme.COLORS['primary_blue'],
            corner_radius=0,
            height=140
        )
        self.header_frame.pack(fill="x", pady=(0, 40))
        self.header_frame.pack_propagate(False)
        
        # Título principal
        self.main_title = ctk.CTkLabel(
            self.header_frame,
            text="🎓 Proyectos de Lenguajes y Autómatas 2025",
            font=ElegantTheme.FONTS['title'],
            text_color="white"
        )
        self.main_title.pack(pady=(20, 5))
        
        # Subtítulo
        self.subtitle = ctk.CTkLabel(
            self.header_frame,
            text="Centro de Control Académico - Selecciona tu proyecto",
            font=ElegantTheme.FONTS['subtitle'],
            text_color=ElegantTheme.COLORS['light_gold']
        )
        self.subtitle.pack(pady=(0, 20))
        
        # Contenedor principal centrado
        self.container_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.container_frame.pack(fill="both", expand=True, padx=80, pady=30)
        
        # Frame para las tarjetas (perfectamente centrado)
        self.main_frame = ctk.CTkFrame(
            self.container_frame,
            fg_color="transparent"
        )
        self.main_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        # Configurar grid para 4 columnas con tamaños iguales
        self.main_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="col")
        self.main_frame.grid_rowconfigure(0, weight=1, uniform="row")
    
    def setup_projects(self):
        """Configurar las tarjetas de proyectos"""
        
        # Definir los proyectos
        projects = [
            {
                'title': 'Calculadora de Proposiciones',
                'description': 'Herramienta avanzada para evaluar expresiones lógicas y generar tablas de verdad completas.',
                'command': [os.path.join(os.getcwd(), 'CalculadoraProposiciones', 'mainx|C.py')],
                'icon': '⚡',
                'is_url': False
            },
            {
                'title': 'Simplificador Booleano',
                'description': 'Simplificador inteligente de expresiones booleanas con análisis paso a paso.',
                'command': [os.path.join(os.getcwd(), 'Proyecto_2_Automatas', 'main.py')],
                'icon': '🔧',
                'is_url': False
            },
            {
                'title': 'Sistema STEM Grafos',
                'description': 'Analizador de rutas y grafos para sistemas STEM con visualización interactiva.',
                'command': [os.path.join(os.getcwd(), 'STEM_Grafo', 'main.py')],
                'icon': '🌐',
                'is_url': False
            },
            {
                'title': 'Calculadora Regex Online',
                'description': 'Herramienta web avanzada para crear, probar y validar expresiones regulares interactivamente.',
                'command': 'https://proyectoregex.onrender.com/',
                'icon': '🔍',
                'is_url': True
            }
        ]
        
        # Crear las tarjetas con tamaños uniformes
        for i, project in enumerate(projects):
            card = ProjectCard(
                self.main_frame,
                title=project['title'],
                description=project['description'],
                command=project['command'],
                icon_text=project['icon'],
                is_url=project['is_url'],
                width=280,
                height=500
            )
            card.grid(row=0, column=i, padx=15, pady=40, sticky="nsew")
        
        # Footer con información adicional
        self.footer_frame = ctk.CTkFrame(
            self,
            fg_color=ElegantTheme.COLORS['secondary_blue'],
            corner_radius=0,
            height=80
        )
        self.footer_frame.pack(fill="x", side="bottom")
        self.footer_frame.pack_propagate(False)
        
        self.footer_label = ctk.CTkLabel(
            self.footer_frame,
            text="💡 Desarrollado con Python & CustomTkinter | Universidad Rafael Landívar 2025",
            font=('Segoe UI', 14),
            text_color="white"
        )
        self.footer_label.pack(pady=25)

def main():
    """Función principal"""
    try:
        # Crear y ejecutar la aplicación
        app = MainLauncher()
        app.mainloop()
    except Exception as e:
        print(f"Error al iniciar la aplicación: {e}")
        messagebox.showerror("Error", f"No se pudo iniciar la aplicación:\n{str(e)}")

if __name__ == "__main__":
    main()