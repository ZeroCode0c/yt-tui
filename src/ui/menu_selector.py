"""
Selector de menú interactivo usando Textual
"""

from textual.app import App, ComposeResult
from textual.widgets import Static, Footer
from textual import events
from rich.text import Text
from typing import Callable, Optional, Any

try:
    from config.settings import UI_COLORS
except ImportError:
    from ..config.settings import UI_COLORS


class MenuSelector(App):
    """Aplicación de menú interactivo con navegación por teclado"""
    
    CSS = f"""
    #menu-container {{
        background: {UI_COLORS['background']};
        color: {UI_COLORS['primary']};
        border: round {UI_COLORS['accent']};
        padding: 2 4;
        height: auto;
        width: auto;
        margin: 1 2;
    }}
    
    Footer {{
        background: {UI_COLORS['background']};
        color: {UI_COLORS['primary']};
    }}
    """
    
    def __init__(self, opciones: list[str], titulo: str = "Select", 
                 on_change: Optional[Callable[[str, str], Any]] = None, 
                 show_footer: bool = True):
        """
        Inicializa el selector de menú
        
        Args:
            opciones: Lista de opciones del menú
            titulo: Título del menú
            on_change: Callback cuando cambia la selección
            show_footer: Si mostrar el footer con instrucciones
        """
        self.opciones = opciones
        self.titulo = titulo
        self.resultado = None
        self.indice_actual = 0
        self.on_change = on_change
        self.show_footer = show_footer
        super().__init__()

    def compose(self) -> ComposeResult:
        """Compone la interfaz del menú"""
        yield Static(self._render_menu(), id="menu-container")
        if self.show_footer:
            yield Footer()

    def _render_menu(self) -> Text:
        """Renderiza el contenido del menú"""
        text = Text()
        title = Text(f"❯ {self.titulo}", style=f"bold {UI_COLORS['accent']}")
        text.append(title)
        text.append("\n\n")
        
        for i, opcion in enumerate(self.opciones):
            if i == self.indice_actual:
                text.append("▶ ", style=f"bold {UI_COLORS['text']} blink")
            else:
                text.append("  ")
            text.append(f"{opcion}\n")
        
        instructions = Text(
            "\n↑/↓ Navegar • Enter Seleccionar • Esc Cancelar", 
            style=f"dim {UI_COLORS['accent']}"
        )
        text.append(instructions)
        return text

    def on_key(self, event: events.Key):
        """Maneja los eventos de teclado"""
        prev_index = self.indice_actual
        
        if event.key == 'up':
            self.indice_actual = max(0, self.indice_actual - 1)
            self.query_one(Static).update(self._render_menu())
        elif event.key == 'down':
            self.indice_actual = min(len(self.opciones) - 1, self.indice_actual + 1)
            self.query_one(Static).update(self._render_menu())
        elif event.key == 'enter':
            self.resultado = self.opciones[self.indice_actual]
            self.exit()
        elif event.key == 'escape':
            self.exit()

        # Llamar callback si hay cambio de selección
        if self.on_change and prev_index != self.indice_actual:
            self.on_change(self.opciones[self.indice_actual], self.opciones[prev_index])


def selector(opciones: list[str], titulo: str = "Select", 
             on_change: Optional[Callable[[str, str], Any]] = None) -> Optional[str]:
    """
    Función de conveniencia para mostrar un selector de menú
    
    Args:
        opciones: Lista de opciones del menú
        titulo: Título del menú
        on_change: Callback cuando cambia la selección
        
    Returns:
        La opción seleccionada o None si se canceló
    """
    app = MenuSelector(opciones, titulo, on_change)
    app.run()
    return app.resultado
