import ctypes
import json
import os
import sys
import time
import tkinter as tk
from ctypes import wintypes
from pathlib import Path
from tkinter import messagebox, ttk


APP_NAME = "MemCleaner"
DEFAULT_SETTINGS = {
    "auto_refresh": True,
    "refresh_seconds": 3,
    "warning_threshold": 85,
    "confirm_optimization": True,
    "theme": "system",
    "language": "en",
    "auto_optimize": False,
    "hide_windows_processes": True,
}
EXCLUDED_PIDS = {0, 4}
PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
PROCESS_SET_QUOTA = 0x0100
TH32CS_SNAPPROCESS = 0x00000002
INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value
AUTO_OPTIMIZE_COOLDOWN = 60
AUTO_OPTIMIZE_MAX_PROCESSES = 5
AUTO_OPTIMIZE_MIN_WORKING_SET = 64 * 1024 * 1024
AUTO_OPTIMIZATION_STEP_DELAY_MS = 250
MANUAL_OPTIMIZATION_STEP_DELAY_MS = 120
PROTECTED_PROCESS_NAMES = {
    "csrss.exe",
    "dwm.exe",
    "lsass.exe",
    "registry",
    "services.exe",
    "smss.exe",
    "system",
    "system idle process",
    "wininit.exe",
    "winlogon.exe",
}

TRANSLATIONS = {
    "pt": {
        "MemCleaner — Memory manager": "MemCleaner — Gerenciador de memória",
        "Memory management, made simple": "Monitoramento simples e seguro da memória",
        "Monitoring your system": "Acompanhando o sistema",
        "High memory usage": "Uso de memória elevado",
        "System query error": "Erro ao consultar o sistema",
        "Overview": "Visão geral",
        "Settings": "Configurações",
        "PHYSICAL MEMORY": "MEMÓRIA FÍSICA",
        "Loading...": "Carregando…",
        "used of": "usados de",
        "Available:": "Disponível:",
        "Optimization mode": "Modo de otimização",
        "Manual": "Manual",
        "Automatic": "Automático",
        "Optimize now": "Otimizar agora",
        "Yes": "Sim",
        "No": "Não",
        "Starting optimization...": "Iniciando a otimização...",
        "Optimizing process {current} of {total}...": "Otimizando processo {current} de {total}...",
        "Optimization complete: {succeeded} of {total} process(es) succeeded.": "Otimização concluída: {succeeded} de {total} processo(s) concluído(s).",
        "Automatic optimization is running.": "Otimização automática em andamento.",
        "Optimization is already in progress.": "Já existe uma otimização em andamento.",
        "Wait for optimization to finish before changing settings.": "Aguarde a conclusão da otimização antes de alterar as configurações.",
        "Automatic mode": "Modo automático",
        "Enable automatic mode?": "Ativar modo automático?",
        "Enter a whole number for the high usage alert.": "Informe um número inteiro para o aviso de uso elevado.",
        "Automatic refresh must be on or off.": "A atualização automática deve estar ativada ou desativada.",
        "Refresh interval must be 2, 3, 5, 10, or 30 seconds.": "O intervalo precisa ser 2, 3, 5, 10 ou 30 segundos.",
        "High usage alert must be between 60% and 95%.": "O alerta de uso deve estar entre 60% e 95%.",
        "Optimization confirmation must be on or off.": "A confirmação deve estar ativada ou desativada.",
        "Theme must be system, light, or dark.": "O tema precisa ser padrão do sistema, claro ou escuro.",
        "Language must be English or Portuguese.": "O idioma precisa ser inglês ou português.",
        "Automatic optimization must be on or off.": "O modo automático deve estar ativado ou desativado.",
        "The Windows process visibility option must be on or off.": "A opção de ocultar processos do Windows deve estar ativada ou desativada.",
        "Select processes below, or let MemCleaner help when memory use is high.": "Selecione processos abaixo ou deixe o MemCleaner ajudar quando o uso de memória estiver alto.",
        "Reduce selected memory": "Reduzir memória selecionada",
        "Automatic mode acts only above your alert threshold, on large non-Windows processes, at most once per minute.": "O modo automático só atua acima do limite de alerta, em processos grandes que não são do Windows, no máximo uma vez por minuto.",
        "Automatic mode starts with one safe pass, then runs above the alert threshold at most once per minute.": "O modo automático começa com uma otimização segura e depois atua acima do limite de alerta, no máximo uma vez por minuto.",
        "Waiting for memory usage to reach {threshold}% (current: {usage}%).": "Aguardando o uso de memória chegar a {threshold}% (atual: {usage}%).",
        "No eligible non-Windows process currently meets the minimum memory threshold.": "Nenhum processo não-Windows elegível atingiu o uso mínimo de memória.",
        "Next automatic cleanup in {seconds} sec.": "Próxima otimização automática em {seconds} s.",
        "Running processes": "Processos em execução",
        "Select one or more items (Ctrl/Shift)": "Selecione um ou mais itens (Ctrl/Shift)",
        "Updated at {time}": "Atualizado às {time}",
        "Refresh now": "Atualizar agora",
        "PROCESS": "PROCESSO",
        "WORKING SET": "MEMÓRIA DE TRABALHO",
        "Preferences": "Preferências",
        "Choose how MemCleaner looks and behaves.": "Escolha a aparência e o comportamento do MemCleaner.",
        "Automatically refresh data": "Atualizar dados automaticamente",
        "Refreshes the dashboard and process list in the background.": "Atualiza o painel e a lista de processos em segundo plano.",
        "Refresh interval": "Intervalo de atualização",
        "How often system data is read.": "Frequência da leitura do sistema.",
        "High usage alert": "Aviso de uso elevado",
        "Warn when RAM usage reaches this value.": "Sinaliza quando o uso de RAM atingir este valor.",
        "Confirm before optimizing": "Confirmar antes de otimizar",
        "Ask before reducing memory for selected processes.": "Mostra uma confirmação antes de reduzir a memória dos processos escolhidos.",
        "Appearance": "Aparência",
        "Theme": "Tema",
        "Follow Windows": "Padrão do sistema",
        "Light": "Claro",
        "Dark": "Escuro",
        "Language": "Idioma",
        "English": "Inglês",
        "Portuguese": "Português",
        "Hide Windows processes": "Ocultar processos do Windows",
        "Hides Windows system processes and always protects them from optimization.": "Oculta processos do sistema Windows e sempre os protege da otimização.",
        "Restore defaults": "Restaurar padrões",
        "Save settings": "Salvar configurações",
        "Settings are saved for your Windows account only.": "As configurações são salvas somente para sua conta do Windows.",
        "Settings saved.": "Configurações salvas.",
        "Select at least one process from the list.": "Selecione ao menos um processo na lista.",
        "MemCleaner cannot optimize itself. Remove it from the selection.": "O MemCleaner não pode reduzir a própria memória. Remova-o da seleção.",
        "Could not enable automatic mode": "Não foi possível ativar o modo automático",
        "Automatic mode only reduces the working sets of large, non-Windows processes when memory usage reaches your alert threshold. It never closes applications, and may make them temporarily slower. Continue?": "O modo automático só reduz a memória de trabalho de processos grandes que não são do Windows quando o uso atingir o limite de alerta. Ele nunca fecha aplicativos e pode deixá-los temporariamente mais lentos. Continuar?",
        "Reduce the working set of {count} selected process(es)?\n\nThis does not close applications. They may temporarily slow down when accessing data again; Windows already manages memory automatically.": "Solicitar a redução da memória residente de {count} processo(s)?\n\nIsso não encerra os aplicativos. Eles podem ficar temporariamente mais lentos ao acessar dados novamente; o Windows já gerencia a memória automaticamente.",
        "Saved settings could not be read. Defaults will be used.\n\nDetails: {error}": "Não foi possível ler as configurações salvas. Os valores padrão serão usados.\n\nDetalhes: {error}",
        "Could not save settings.\n\n{error}": "Não foi possível salvar as configurações.\n\n{error}",
        "Could not read the system memory.\n\n{error}": "Não foi possível consultar a memória do sistema.\n\n{error}",
        "Windows system processes are protected and were skipped: {names}": "Os processos do sistema Windows são protegidos e foram ignorados: {names}",
        "Completed for {succeeded} process(es); {failed} could not be processed.\n\n{details}": "Solicitação concluída para {succeeded} processo(s); {failed} não puderam ser processados.\n\n{details}",
        "Request sent to {count} process(es). Available memory may not increase immediately.": "Solicitação enviada para {count} processo(s). A memória disponível pode não aumentar imediatamente.",
        "Automatic mode enabled. Optimization runs only when memory usage is high.": "Modo automático ativado. A otimização só ocorre quando o uso de memória está elevado.",
        "Automatic mode disabled.": "Modo automático desativado.",
        "Automatic optimization requested for {count} process(es).": "Solicitação de otimização automática para {count} processo(s).",
        "Automatic optimization requested for {count} process(es); {failed} could not be processed.": "Solicitação de otimização automática para {count} processo(s); {failed} não puderam ser processados.",
        "Automatic optimization skipped {failed} process(es): {reason}": "A otimização automática não foi aplicada a {failed} processo(s): {reason}",
        "Could not create the process snapshot.": "Não foi possível criar a lista de processos.",
        "Could not open this process safely.": "Não foi possível abrir este processo com segurança.",
        "Could not determine whether this is a Windows process.": "Não foi possível determinar se este processo pertence ao Windows.",
        "Working set optimization requested.": "Solicitação de redução da memória de trabalho enviada.",
    },
    "en": {},
}


class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", wintypes.DWORD),
        ("dwMemoryLoad", wintypes.DWORD),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


class PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [
        ("dwSize", wintypes.DWORD),
        ("cntUsage", wintypes.DWORD),
        ("th32ProcessID", wintypes.DWORD),
        ("th32DefaultHeapID", ctypes.c_size_t),
        ("th32ModuleID", wintypes.DWORD),
        ("cntThreads", wintypes.DWORD),
        ("th32ParentProcessID", wintypes.DWORD),
        ("pcPriClassBase", ctypes.c_long),
        ("dwFlags", wintypes.DWORD),
        ("szExeFile", wintypes.WCHAR * 260),
    ]


class PROCESS_MEMORY_COUNTERS_EX(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD),
        ("PageFaultCount", wintypes.DWORD),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
        ("PrivateUsage", ctypes.c_size_t),
    ]


kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
psapi = ctypes.WinDLL("psapi", use_last_error=True)

kernel32.GlobalMemoryStatusEx.argtypes = [ctypes.POINTER(MEMORYSTATUSEX)]
kernel32.GlobalMemoryStatusEx.restype = wintypes.BOOL
kernel32.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
kernel32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
kernel32.Process32FirstW.argtypes = [
    wintypes.HANDLE,
    ctypes.POINTER(PROCESSENTRY32W),
]
kernel32.Process32FirstW.restype = wintypes.BOOL
kernel32.Process32NextW.argtypes = [
    wintypes.HANDLE,
    ctypes.POINTER(PROCESSENTRY32W),
]
kernel32.Process32NextW.restype = wintypes.BOOL
kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.QueryFullProcessImageNameW.argtypes = [
    wintypes.HANDLE,
    wintypes.DWORD,
    wintypes.LPWSTR,
    ctypes.POINTER(wintypes.DWORD),
]
kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
kernel32.CloseHandle.restype = wintypes.BOOL
psapi.GetProcessMemoryInfo.argtypes = [
    wintypes.HANDLE,
    ctypes.POINTER(PROCESS_MEMORY_COUNTERS_EX),
    wintypes.DWORD,
]
psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
psapi.EmptyWorkingSet.argtypes = [wintypes.HANDLE]
psapi.EmptyWorkingSet.restype = wintypes.BOOL


def format_bytes(value):
    amount = float(value)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if amount < 1024 or unit == "TB":
            return f"{amount:.1f} {unit}" if unit != "B" else f"{int(amount)} B"
        amount /= 1024


def resource_path(relative_path):
    base_path = getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)
    return Path(base_path) / relative_path


def get_memory_status():
    status = MEMORYSTATUSEX()
    status.dwLength = ctypes.sizeof(status)
    if not kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        raise ctypes.WinError(ctypes.get_last_error())
    return {
        "total": status.ullTotalPhys,
        "available": status.ullAvailPhys,
        "used": status.ullTotalPhys - status.ullAvailPhys,
        "percent": status.dwMemoryLoad,
    }


def get_process_image_path(handle):
    buffer = ctypes.create_unicode_buffer(32768)
    size = wintypes.DWORD(len(buffer))
    if not kernel32.QueryFullProcessImageNameW(handle, 0, buffer, ctypes.byref(size)):
        return None
    return buffer.value


def is_windows_process(image_path, process_name, windows_dir=None):
    if process_name.casefold() in PROTECTED_PROCESS_NAMES:
        return True
    if not image_path:
        return False
    windows_dir = windows_dir or os.environ.get("WINDIR", r"C:\Windows")
    root = os.path.normcase(os.path.abspath(windows_dir)).rstrip("\\") + "\\"
    image = os.path.normcase(os.path.abspath(image_path))
    return image.startswith(root)


def list_processes(hide_windows=False):
    snapshot = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
    if snapshot == INVALID_HANDLE_VALUE:
        raise ctypes.WinError(ctypes.get_last_error())

    processes = []
    entry = PROCESSENTRY32W()
    entry.dwSize = ctypes.sizeof(entry)
    try:
        has_process = kernel32.Process32FirstW(snapshot, ctypes.byref(entry))
        while has_process:
            pid = entry.th32ProcessID
            if pid not in EXCLUDED_PIDS:
                handle = kernel32.OpenProcess(
                    PROCESS_QUERY_INFORMATION | PROCESS_QUERY_LIMITED_INFORMATION,
                    False,
                    pid,
                )
                if handle:
                    try:
                        counters = PROCESS_MEMORY_COUNTERS_EX()
                        counters.cb = ctypes.sizeof(counters)
                        image_path = get_process_image_path(handle)
                        is_windows = is_windows_process(
                            image_path, entry.szExeFile
                        )
                        if (
                            not (hide_windows and is_windows)
                            and psapi.GetProcessMemoryInfo(
                                handle, ctypes.byref(counters), counters.cb
                            )
                        ):
                            processes.append(
                                {
                                    "pid": pid,
                                    "name": entry.szExeFile,
                                    "working_set": counters.WorkingSetSize,
                                    "image_path": image_path,
                                    "is_windows": is_windows,
                                }
                            )
                    finally:
                        kernel32.CloseHandle(handle)
            has_process = kernel32.Process32NextW(snapshot, ctypes.byref(entry))
    finally:
        kernel32.CloseHandle(snapshot)
    return sorted(processes, key=lambda process: process["working_set"], reverse=True)


def reduce_working_set(pid):
    if pid in EXCLUDED_PIDS:
        return False, 5
    handle = kernel32.OpenProcess(
        PROCESS_QUERY_INFORMATION
        | PROCESS_QUERY_LIMITED_INFORMATION
        | PROCESS_SET_QUOTA,
        False,
        pid,
    )
    if not handle:
        return False, ctypes.get_last_error()
    try:
        image_path = get_process_image_path(handle)
        if image_path is None:
            return False, 5
        process_name = Path(image_path).name
        if is_windows_process(image_path, process_name):
            return False, 5
        if not psapi.EmptyWorkingSet(handle):
            return False, ctypes.get_last_error()
        return True, 0
    finally:
        kernel32.CloseHandle(handle)


def settings_path():
    base = os.environ.get("APPDATA")
    if not base:
        base = str(Path.home() / "AppData" / "Roaming")
    return Path(base) / APP_NAME / "settings.json"


def load_settings():
    path = settings_path()
    if not path.exists():
        return DEFAULT_SETTINGS.copy(), None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        settings = DEFAULT_SETTINGS.copy()
        settings.update(data)
        validate_settings(settings)
        return settings, None
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as error:
        return DEFAULT_SETTINGS.copy(), str(error)


def validate_settings(settings):
    if not isinstance(settings["auto_refresh"], bool):
        raise ValueError("Automatic refresh must be on or off.")
    if settings["refresh_seconds"] not in (2, 3, 5, 10, 30):
        raise ValueError("Refresh interval must be 2, 3, 5, 10, or 30 seconds.")
    if not 60 <= settings["warning_threshold"] <= 95:
        raise ValueError("High usage alert must be between 60% and 95%.")
    if not isinstance(settings["confirm_optimization"], bool):
        raise ValueError("Optimization confirmation must be on or off.")
    if settings["theme"] not in ("system", "light", "dark"):
        raise ValueError("Theme must be system, light, or dark.")
    if settings["language"] not in ("en", "pt"):
        raise ValueError("Language must be English or Portuguese.")
    if not isinstance(settings["auto_optimize"], bool):
        raise ValueError("Automatic optimization must be on or off.")
    if not isinstance(settings["hide_windows_processes"], bool):
        raise ValueError("The Windows process visibility option must be on or off.")


def select_auto_candidates(processes, own_pid, limit=AUTO_OPTIMIZE_MAX_PROCESSES):
    candidates = [
        process
        for process in processes
        if process["pid"] != own_pid
        and not process["is_windows"]
        and process["working_set"] >= AUTO_OPTIMIZE_MIN_WORKING_SET
    ]
    candidates.sort(key=lambda process: process["working_set"], reverse=True)
    return candidates[:limit]


class MemCleanerApp:
    PALETTES = {
        "light": {
            "BG": "#F3F6FB",
            "CARD": "#FFFFFF",
            "INK": "#17233B",
            "MUTED": "#71809A",
            "BLUE": "#3478F6",
            "GREEN": "#1FA97A",
            "BORDER": "#E3E9F2",
            "HEADER": "#17233B",
            "HEADER_MUTED": "#B9C6DC",
            "TAB_BG": "#E8EDF5",
            "ALT": "#F7F9FC",
            "HOVER": "#EFF3F9",
            "HOVER_ACTIVE": "#E1E8F2",
            "PROGRESS_TROUGH": "#E9EEF6",
            "SELECTED": "#E6F0FF",
            "ROW_ALT": "#F8FAFD",
            "WARNING": "#F0A544",
            "WARNING_TEXT": "#FFD08A",
            "OK_TEXT": "#A8E7CF",
        },
        "dark": {
            "BG": "#151A23",
            "CARD": "#202734",
            "INK": "#E8EDF6",
            "MUTED": "#A2AEC1",
            "BLUE": "#6EA5FF",
            "GREEN": "#4CC99B",
            "BORDER": "#343F50",
            "HEADER": "#10151D",
            "HEADER_MUTED": "#A2AEC1",
            "TAB_BG": "#293342",
            "ALT": "#252E3D",
            "HOVER": "#2B3545",
            "HOVER_ACTIVE": "#364357",
            "PROGRESS_TROUGH": "#343F50",
            "SELECTED": "#2C4261",
            "ROW_ALT": "#242D3A",
            "WARNING": "#E5A94F",
            "WARNING_TEXT": "#FFD08A",
            "OK_TEXT": "#8DE0BF",
        },
    }

    def __init__(self, root):
        self.root = root
        self.settings, settings_error = load_settings()
        self.refresh_job = None
        self.auto_optimize_last_run = 0.0
        self.auto_optimize_needs_initial_run = self.settings["auto_optimize"]
        self.optimization_state = None
        self.optimization_job = None
        self.optimization_hide_job = None
        self.active_tab = "overview"
        self.build_ui()
        self.load_settings_into_form()
        self.refresh_data()
        if settings_error:
            messagebox.showwarning(
                self.tr(APP_NAME),
                self.tr(
                    "Saved settings could not be read. Defaults will be used.\n\nDetails: {error}",
                    error=settings_error,
                ),
                parent=self.root,
            )

    def tr(self, text, **values):
        translated = TRANSLATIONS.get(self.settings.get("language", "en"), {}).get(
            text, text
        )
        return translated.format(**values) if values else translated

    def system_theme(self):
        try:
            import winreg

            key_path = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path) as key:
                use_light_theme, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            return "light" if use_light_theme else "dark"
        except (OSError, ImportError):
            return "light"

    def apply_palette(self):
        selected_theme = self.settings["theme"]
        if selected_theme == "system":
            selected_theme = self.system_theme()
        self.__dict__.update(self.PALETTES[selected_theme])

    def ask_confirmation(self, title, message):
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.configure(bg=self.CARD)
        dialog.transient(self.root)
        dialog.resizable(False, False)

        result = tk.BooleanVar(value=False)

        def finish(answer):
            result.set(answer)
            dialog.destroy()

        def finish_from_key(event):
            finish(event.keysym == "Return")
            return "break"

        tk.Label(
            dialog,
            text=message,
            bg=self.CARD,
            fg=self.INK,
            justify="left",
            wraplength=420,
            padx=24,
            pady=20,
        ).pack(fill="both", expand=True)
        buttons = tk.Frame(dialog, bg=self.CARD, padx=20)
        buttons.pack(fill="x", pady=(0, 18))
        tk.Button(
            buttons,
            text=self.tr("No"),
            command=lambda: finish(False),
            bg=self.HOVER,
            fg=self.INK,
            activebackground=self.HOVER_ACTIVE,
            relief="flat",
            cursor="hand2",
            padx=18,
            pady=8,
        ).pack(side="right", padx=(8, 0))
        yes_button = tk.Button(
            buttons,
            text=self.tr("Yes"),
            command=lambda: finish(True),
            bg=self.BLUE,
            fg="white",
            activebackground=self.BLUE,
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            padx=18,
            pady=8,
        )
        yes_button.pack(side="right")
        dialog.protocol("WM_DELETE_WINDOW", lambda: finish(False))
        dialog.bind("<Escape>", finish_from_key)
        dialog.bind("<Return>", finish_from_key)
        dialog.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        dialog.grab_set()
        yes_button.focus_set()
        self.root.wait_window(dialog)
        return result.get()

    def build_ui(self):
        for job in getattr(self, "_tab_animation_jobs", {}).values():
            self.root.after_cancel(job)
        self._tab_animation_jobs = {}
        self._tab_hover_amounts = {}
        self._tab_hovered = {}
        for child in self.root.winfo_children():
            child.destroy()
        self.apply_palette()
        self.root.title(self.tr("MemCleaner — Memory manager"))
        self.root.geometry("940x720")
        self.root.minsize(780, 620)
        self.root.configure(bg=self.BG)
        self.root.option_add("*Font", ("Segoe UI", 10))
        self.logo_source = tk.PhotoImage(
            file=str(resource_path(Path("assets") / "memcleaner-logo.png"))
        )
        sample = max(1, (self.logo_source.width() + 63) // 64)
        self.logo_image = self.logo_source.subsample(sample, sample)
        self.root.iconphoto(True, self.logo_image)

        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background=self.CARD,
            fieldbackground=self.CARD,
            foreground=self.INK,
            rowheight=34,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview",
            selectbackground=self.SELECTED,
            selectforeground=self.INK,
        )
        style.configure(
            "Treeview.Heading",
            background=self.ALT,
            foreground=self.MUTED,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padding=(10, 9),
        )
        style.map("Treeview.Heading", background=[("active", self.HOVER)])
        style.configure(
            "Horizontal.TProgressbar",
            troughcolor=self.PROGRESS_TROUGH,
            background=self.BLUE,
            bordercolor=self.PROGRESS_TROUGH,
            lightcolor=self.BLUE,
            darkcolor=self.BLUE,
            thickness=12,
        )
        style.configure(
            "Warning.Horizontal.TProgressbar",
            troughcolor=self.PROGRESS_TROUGH,
            background=self.WARNING,
            bordercolor=self.PROGRESS_TROUGH,
            lightcolor=self.WARNING,
            darkcolor=self.WARNING,
            thickness=12,
        )
        style.configure(
            "Optimization.Horizontal.TProgressbar",
            troughcolor=self.PROGRESS_TROUGH,
            background=self.GREEN,
            bordercolor=self.PROGRESS_TROUGH,
            lightcolor=self.GREEN,
            darkcolor=self.GREEN,
            thickness=8,
        )
        style.configure(
            "TCombobox",
            fieldbackground=self.CARD,
            background=self.HOVER,
            foreground=self.INK,
            arrowcolor=self.INK,
            font=("Segoe UI", 10),
            padding=(8, 5),
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", self.CARD)],
            foreground=[("readonly", self.INK)],
        )

        header = tk.Frame(self.root, bg=self.HEADER, padx=28, pady=20)
        header.pack(fill="x")
        tk.Label(header, image=self.logo_image, bg=self.HEADER).pack(
            side="left", padx=(0, 14)
        )
        title_box = tk.Frame(header, bg=self.HEADER)
        title_box.pack(side="left")
        tk.Label(
            title_box,
            text="MemCleaner",
            bg=self.HEADER,
            fg="white",
            font=("Segoe UI", 19, "bold"),
        ).pack(anchor="w")
        tk.Label(
            title_box,
            text=self.tr("Memory management, made simple"),
            bg=self.HEADER,
            fg=self.HEADER_MUTED,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(3, 0))
        self.header_status = tk.Label(
            header,
            text=f"●  {self.tr('Monitoring your system')}",
            bg=self.HEADER,
            fg=self.OK_TEXT,
            font=("Segoe UI", 9, "bold"),
        )
        self.header_status.pack(side="right", anchor="center")

        content = tk.Frame(self.root, bg=self.BG, padx=24, pady=18)
        content.pack(fill="both", expand=True)
        self.tab_bar = tk.Frame(content, bg=self.BG)
        self.tab_bar.pack(fill="x", pady=(0, 14))
        self.tab_buttons = {}
        self.tab_indicators = {}
        for name, label in (
            ("overview", self.tr("Overview")),
            ("settings", self.tr("Settings")),
        ):
            tab = tk.Frame(self.tab_bar, bg=self.BG)
            tab.pack(side="left", fill="x", expand=True, padx=(0, 6))
            button = tk.Button(
                tab,
                text=label,
                command=lambda selected=name: self.set_active_tab(selected),
                bg=self.TAB_BG,
                fg=self.MUTED,
                activebackground=self.HOVER,
                activeforeground=self.BLUE,
                relief="flat",
                bd=0,
                cursor="hand2",
                padx=16,
                pady=9,
                width=20,
                font=("Segoe UI", 9),
            )
            button.pack(fill="x")
            button.bind(
                "<Enter>",
                lambda event, selected=name: self.set_tab_hover(
                    selected, event.type == tk.EventType.Enter
                ),
            )
            button.bind(
                "<Leave>",
                lambda event, selected=name: self.set_tab_hover(
                    selected, event.type == tk.EventType.Enter
                ),
            )
            self.tab_buttons[name] = button
            indicator = tk.Frame(tab, bg=self.BG, height=2)
            indicator.pack(fill="x")
            self.tab_indicators[name] = indicator

        self.page_container = tk.Frame(content, bg=self.BG)
        self.page_container.pack(fill="both", expand=True)
        self.overview = tk.Frame(self.page_container, bg=self.BG)
        self.settings_tab = tk.Frame(self.page_container, bg=self.BG)
        self.build_overview()
        self.build_settings()
        self.set_active_tab(self.active_tab)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def set_active_tab(self, selected):
        self.active_tab = selected
        self.overview.pack_forget()
        self.settings_tab.pack_forget()
        page = self.overview if selected == "overview" else self.settings_tab
        page.pack(fill="both", expand=True)
        for name, button in self.tab_buttons.items():
            active = name == selected
            button.configure(
                bg=self.CARD if active else self.TAB_BG,
                fg=self.BLUE if active else self.MUTED,
                font=("Segoe UI", 9, "bold" if active else "normal"),
            )
            self.tab_indicators[name].configure(
                bg=self.BLUE if active else self.BG
            )
            self.animate_tab(name, self._tab_hovered.get(name, False))

    def set_tab_hover(self, name, hovered):
        self._tab_hovered[name] = hovered
        self.animate_tab(name, hovered)

    def animate_tab(self, name, hover):
        jobs = getattr(self, "_tab_animation_jobs", {})
        if name in jobs:
            self.root.after_cancel(jobs.pop(name))
        button = self.tab_buttons[name]
        start = self._tab_hover_amounts.get(name, 0.0)
        target = 1.0 if hover or name == self.active_tab else 0.0
        started = time.monotonic()
        duration = 0.15

        def step():
            progress = min((time.monotonic() - started) / duration, 1.0)
            eased = 1 - (1 - progress) ** 3
            amount = start + (target - start) * eased
            self._tab_hover_amounts[name] = amount
            button.configure(
                padx=16 + round(2 * amount),
                pady=9 + round(2 * amount),
                font=(
                    "Segoe UI",
                    9 + round(amount),
                    "bold" if name == self.active_tab else "normal",
                ),
            )
            if progress < 1:
                jobs[name] = self.root.after(12, step)
            else:
                jobs.pop(name, None)

        step()

    def build_overview(self):
        summary = tk.Frame(self.overview, bg=self.BG)
        summary.pack(fill="x", pady=(0, 14))
        memory_card = tk.Frame(
            summary,
            bg=self.CARD,
            padx=22,
            pady=18,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )
        memory_card.pack(side="left", fill="both", expand=True, padx=(0, 8))
        tk.Label(
            memory_card,
            text=self.tr("PHYSICAL MEMORY"),
            bg=self.CARD,
            fg=self.MUTED,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")
        values = tk.Frame(memory_card, bg=self.CARD)
        values.pack(fill="x", pady=(12, 8))
        self.usage_label = tk.Label(
            values, text="--%", bg=self.CARD, fg=self.INK, font=("Segoe UI", 28, "bold")
        )
        self.usage_label.pack(side="left")
        self.ram_detail = tk.Label(
            values, text=self.tr("Loading..."), bg=self.CARD, fg=self.MUTED
        )
        self.ram_detail.pack(side="left", padx=(12, 0), pady=(10, 0))
        self.memory_bar = ttk.Progressbar(
            memory_card, style="Horizontal.TProgressbar", maximum=100
        )
        self.memory_bar.pack(fill="x", pady=(4, 8))
        self.ram_available = tk.Label(
            memory_card,
            text=f"{self.tr('Available:')} --",
            bg=self.CARD,
            fg=self.MUTED,
            font=("Segoe UI", 9),
        )
        self.ram_available.pack(anchor="w")

        action_card = tk.Frame(
            summary,
            bg=self.CARD,
            padx=20,
            pady=18,
            width=260,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )
        action_card.pack(side="right", fill="y", padx=(8, 0))
        action_card.pack_propagate(False)
        tk.Label(
            action_card,
            text=self.tr("Optimization mode"),
            bg=self.CARD,
            fg=self.INK,
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w")
        mode = tk.Frame(action_card, bg=self.CARD)
        mode.pack(fill="x", pady=(8, 8))
        self.mode_var = tk.StringVar(
            value="automatic" if self.settings["auto_optimize"] else "manual"
        )
        for value, label in (
            ("manual", self.tr("Manual")),
            ("automatic", self.tr("Automatic")),
        ):
            tk.Radiobutton(
                mode,
                text=label,
                value=value,
                variable=self.mode_var,
                command=self.change_optimization_mode,
                bg=self.CARD,
                fg=self.INK,
                activebackground=self.CARD,
                activeforeground=self.BLUE,
                selectcolor=self.CARD,
                cursor="hand2",
                font=("Segoe UI", 9, "bold"),
            ).pack(side="left", padx=(0, 8))
        self.mode_description = tk.Label(
            action_card,
            text=self.tr(
                "Select processes below, or let MemCleaner help when memory use is high."
            ),
            bg=self.CARD,
            fg=self.MUTED,
            wraplength=220,
            justify="left",
            font=("Segoe UI", 9),
        )
        self.mode_description.pack(anchor="w", pady=(0, 10))
        self.optimize_button = tk.Button(
            action_card,
            text=self.tr("Reduce selected memory"),
            command=self.activate_optimization,
            bg=self.BLUE,
            fg="white",
            activebackground=self.BLUE,
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=10,
            font=("Segoe UI", 9, "bold"),
        )
        self.optimize_button.pack(fill="x")
        self.optimization_progress_container = tk.Frame(action_card, bg=self.CARD)
        self.optimization_progress_label = tk.Label(
            self.optimization_progress_container,
            text="",
            bg=self.CARD,
            fg=self.MUTED,
            font=("Segoe UI", 8),
        )
        self.optimization_progress_label.pack(anchor="w", pady=(2, 4))
        self.optimization_progress = ttk.Progressbar(
            self.optimization_progress_container,
            style="Optimization.Horizontal.TProgressbar",
            mode="determinate",
            maximum=100,
        )
        self.optimization_progress.pack(fill="x")
        self.optimization_progress_container.pack_forget()
        self.auto_status_label = tk.Label(
            action_card,
            text=self.tr(
                "Automatic mode acts only above your alert threshold, on large non-Windows processes, at most once per minute."
            ),
            bg=self.CARD,
            fg=self.MUTED,
            wraplength=220,
            justify="left",
            font=("Segoe UI", 8),
        )
        self.auto_status_label.pack(anchor="w", pady=(8, 0))
        self.update_optimization_mode_controls()

        list_card = tk.Frame(
            self.overview,
            bg=self.CARD,
            padx=18,
            pady=15,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )
        list_card.pack(fill="both", expand=True)
        list_header = tk.Frame(list_card, bg=self.CARD)
        list_header.pack(fill="x", pady=(0, 10))
        tk.Label(
            list_header,
            text=self.tr("Running processes"),
            bg=self.CARD,
            fg=self.INK,
            font=("Segoe UI", 12, "bold"),
        ).pack(side="left")
        tk.Label(
            list_header,
            text=self.tr("Select one or more items (Ctrl/Shift)"),
            bg=self.CARD,
            fg=self.MUTED,
            font=("Segoe UI", 9),
        ).pack(side="left", padx=(12, 0))
        self.updated_label = tk.Label(
            list_header, text="", bg=self.CARD, fg=self.MUTED, font=("Segoe UI", 9)
        )
        self.updated_label.pack(side="right")
        tk.Button(
            list_header,
            text=self.tr("Refresh now"),
            command=self.refresh_data,
            bg=self.HOVER,
            fg=self.INK,
            activebackground=self.HOVER_ACTIVE,
            relief="flat",
            cursor="hand2",
            padx=10,
            pady=6,
            font=("Segoe UI", 8, "bold"),
        ).pack(side="right", padx=(0, 12))
        self.hide_windows_var = tk.BooleanVar(
            value=self.settings["hide_windows_processes"]
        )
        tk.Checkbutton(
            list_header,
            text=self.tr("Hide Windows processes"),
            variable=self.hide_windows_var,
            command=self.set_hide_windows_processes,
            bg=self.CARD,
            fg=self.MUTED,
            activebackground=self.CARD,
            selectcolor=self.CARD,
            cursor="hand2",
            font=("Segoe UI", 9),
        ).pack(side="right", padx=(8, 12))

        table_frame = tk.Frame(list_card, bg=self.CARD)
        table_frame.pack(fill="both", expand=True)
        columns = ("name", "pid", "memory")
        self.process_table = ttk.Treeview(
            table_frame, columns=columns, show="headings", selectmode="extended"
        )
        self.process_table.heading("name", text=self.tr("PROCESS"))
        self.process_table.heading("pid", text="PID")
        self.process_table.heading("memory", text=self.tr("WORKING SET"))
        self.process_table.column("name", width=420, anchor="w")
        self.process_table.column("pid", width=100, anchor="center")
        self.process_table.column("memory", width=180, anchor="e")
        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.process_table.yview
        )
        self.process_table.configure(yscrollcommand=scrollbar.set)
        self.process_table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.process_table.tag_configure("even", background=self.CARD)
        self.process_table.tag_configure("odd", background=self.ROW_ALT)

    def build_settings(self):
        card = tk.Frame(
            self.settings_tab,
            bg=self.CARD,
            padx=26,
            pady=24,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )
        card.pack(fill="x", pady=(0, 14))
        tk.Label(
            card,
            text=self.tr("Preferences"),
            bg=self.CARD,
            fg=self.INK,
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w")
        tk.Label(
            card,
            text=self.tr("Choose how MemCleaner looks and behaves."),
            bg=self.CARD,
            fg=self.MUTED,
        ).pack(anchor="w", pady=(4, 20))

        self.auto_refresh_var = tk.BooleanVar()
        self.confirm_var = tk.BooleanVar()
        self.threshold_var = tk.IntVar()
        self.interval_var = tk.StringVar()
        self.theme_var = tk.StringVar()
        self.language_var = tk.StringVar()
        self.add_check_setting(
            card,
            "Automatically refresh data",
            "Refreshes the dashboard and process list in the background.",
            self.auto_refresh_var,
        )

        interval_row = tk.Frame(card, bg=self.CARD)
        interval_row.pack(fill="x", pady=(16, 5))
        self.add_setting_label(
            interval_row, "Refresh interval", "How often system data is read."
        ).pack(side="left")
        ttk.Combobox(
            interval_row,
            textvariable=self.interval_var,
            values=("2", "3", "5", "10", "30"),
            state="readonly",
            width=8,
        ).pack(side="right")

        threshold_row = tk.Frame(card, bg=self.CARD)
        threshold_row.pack(fill="x", pady=(16, 5))
        self.add_setting_label(
            threshold_row, "High usage alert", "Warn when RAM usage reaches this value."
        ).pack(side="left")
        tk.Spinbox(
            threshold_row,
            from_=60,
            to=95,
            increment=5,
            textvariable=self.threshold_var,
            width=6,
            relief="solid",
            bd=1,
            bg=self.CARD,
            fg=self.INK,
            insertbackground=self.INK,
            buttonbackground=self.HOVER,
        ).pack(side="right")

        tk.Frame(card, bg=self.BORDER, height=1).pack(fill="x", pady=18)
        self.add_check_setting(
            card,
            "Confirm before optimizing",
            "Ask before reducing memory for selected processes.",
            self.confirm_var,
        )

        tk.Label(
            card,
            text=self.tr("Appearance"),
            bg=self.CARD,
            fg=self.INK,
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w", pady=(20, 6))
        theme_row = tk.Frame(card, bg=self.CARD)
        theme_row.pack(fill="x", pady=(8, 4))
        self.add_setting_label(theme_row, "Theme", "").pack(side="left")
        self.theme_choice = ttk.Combobox(
            theme_row,
            textvariable=self.theme_var,
            values=(
                self.tr("Follow Windows"),
                self.tr("Light"),
                self.tr("Dark"),
            ),
            state="readonly",
            width=18,
        )
        self.theme_choice.pack(side="right")
        self.theme_choice.bind("<<ComboboxSelected>>", self.preview_appearance)
        language_row = tk.Frame(card, bg=self.CARD)
        language_row.pack(fill="x", pady=(12, 4))
        self.add_setting_label(language_row, "Language", "").pack(side="left")
        self.language_choice = ttk.Combobox(
            language_row,
            textvariable=self.language_var,
            values=(self.tr("English"), self.tr("Portuguese")),
            state="readonly",
            width=18,
        )
        self.language_choice.pack(side="right")
        self.language_choice.bind("<<ComboboxSelected>>", self.preview_appearance)

        buttons = tk.Frame(card, bg=self.CARD)
        buttons.pack(fill="x", pady=(24, 0))
        tk.Button(
            buttons,
            text=self.tr("Restore defaults"),
            command=self.restore_defaults,
            bg=self.HOVER,
            fg=self.INK,
            activebackground=self.HOVER_ACTIVE,
            relief="flat",
            cursor="hand2",
            padx=16,
            pady=9,
        ).pack(side="left")
        tk.Button(
            buttons,
            text=self.tr("Save settings"),
            command=self.save_settings,
            bg=self.BLUE,
            fg="white",
            activebackground=self.BLUE,
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            padx=18,
            pady=9,
            font=("Segoe UI", 9, "bold"),
        ).pack(side="right")
        tk.Label(
            self.settings_tab,
            text=self.tr("Settings are saved for your Windows account only."),
            bg=self.BG,
            fg=self.MUTED,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(4, 0))

    def add_setting_label(self, parent, title, description):
        group = tk.Frame(parent, bg=self.CARD)
        tk.Label(
            group,
            text=self.tr(title),
            bg=self.CARD,
            fg=self.INK,
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w")
        tk.Label(
            group,
            text=self.tr(description),
            bg=self.CARD,
            fg=self.MUTED,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(3, 0))
        return group

    def add_check_setting(self, parent, title, description, variable):
        row = tk.Frame(parent, bg=self.CARD)
        row.pack(fill="x", pady=6)
        copy = self.add_setting_label(row, title, description)
        copy.pack(side="left")
        tk.Checkbutton(
            row,
            text="",
            variable=variable,
            bg=self.CARD,
            activebackground=self.CARD,
            selectcolor=self.CARD,
            cursor="hand2",
        ).pack(side="right", padx=8)

    def load_settings_into_form(self):
        self.auto_refresh_var.set(self.settings["auto_refresh"])
        self.interval_var.set(str(self.settings["refresh_seconds"]))
        self.threshold_var.set(self.settings["warning_threshold"])
        self.confirm_var.set(self.settings["confirm_optimization"])
        self.theme_var.set(
            self.tr(
                {
                    "system": "Follow Windows",
                    "light": "Light",
                    "dark": "Dark",
                }[self.settings["theme"]]
            )
        )
        self.language_var.set(
            self.tr("English" if self.settings["language"] == "en" else "Portuguese")
        )

    def collect_settings(self):
        try:
            threshold = int(self.threshold_var.get())
        except (ValueError, tk.TclError):
            raise ValueError(
                self.tr("Enter a whole number for the high usage alert.")
            )
        settings = {
            "auto_refresh": self.auto_refresh_var.get(),
            "refresh_seconds": int(self.interval_var.get()),
            "warning_threshold": threshold,
            "confirm_optimization": self.confirm_var.get(),
            "theme": {
                self.tr("Follow Windows"): "system",
                self.tr("Light"): "light",
                self.tr("Dark"): "dark",
            }.get(self.theme_var.get()),
            "language": {
                self.tr("English"): "en",
                self.tr("Portuguese"): "pt",
            }.get(self.language_var.get()),
            "auto_optimize": self.settings["auto_optimize"],
            "hide_windows_processes": self.settings["hide_windows_processes"],
        }
        validate_settings(settings)
        return settings

    def preview_appearance(self, event):
        if event.widget not in (self.theme_choice, self.language_choice):
            return
        if self.optimization_state is not None:
            messagebox.showinfo(
                self.tr(APP_NAME),
                self.tr("Wait for optimization to finish before changing settings."),
                parent=self.root,
            )
            self.load_settings_into_form()
            return
        try:
            settings = self.collect_settings()
        except (ValueError, tk.TclError) as error:
            messagebox.showerror(
                self.tr(APP_NAME),
                self.tr("Could not save settings.\n\n{error}", error=error),
                parent=self.root,
            )
            return
        self.settings = settings
        self.active_tab = "settings"
        self.build_ui()
        self.load_settings_into_form()
        self.refresh_data()

    def save_settings(self):
        if self.optimization_state is not None:
            messagebox.showinfo(
                self.tr(APP_NAME),
                self.tr("Wait for optimization to finish before changing settings."),
                parent=self.root,
            )
            return
        try:
            settings = self.collect_settings()
            self.write_settings(settings)
        except (OSError, ValueError, tk.TclError) as error:
            messagebox.showerror(
                self.tr(APP_NAME),
                self.tr("Could not save settings.\n\n{error}", error=error),
                parent=self.root,
            )
            return
        self.settings = settings
        self.active_tab = "settings"
        self.build_ui()
        self.load_settings_into_form()
        self.refresh_data()
        messagebox.showinfo(
            self.tr(APP_NAME), self.tr("Settings saved."), parent=self.root
        )

    @staticmethod
    def write_settings(settings):
        path = settings_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(settings, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def restore_defaults(self):
        if self.optimization_state is not None:
            messagebox.showinfo(
                self.tr(APP_NAME),
                self.tr("Wait for optimization to finish before changing settings."),
                parent=self.root,
            )
            return
        original_settings = self.settings
        self.settings = DEFAULT_SETTINGS.copy()
        try:
            self.write_settings(self.settings)
        except OSError as error:
            self.settings = original_settings
            messagebox.showerror(
                self.tr(APP_NAME),
                self.tr("Could not save settings.\n\n{error}", error=error),
                parent=self.root,
            )
            return
        self.active_tab = "settings"
        self.build_ui()
        self.load_settings_into_form()
        self.refresh_data()

    def set_hide_windows_processes(self):
        updated = self.hide_windows_var.get()
        previous = self.settings["hide_windows_processes"]
        self.settings["hide_windows_processes"] = updated
        try:
            self.write_settings(self.settings)
        except OSError as error:
            self.settings["hide_windows_processes"] = previous
            self.hide_windows_var.set(previous)
            messagebox.showerror(
                self.tr(APP_NAME),
                self.tr("Could not save settings.\n\n{error}", error=error),
                parent=self.root,
            )
            return
        self.refresh_data()

    def change_optimization_mode(self):
        enabled = self.mode_var.get() == "automatic"
        previous = self.settings["auto_optimize"]
        if enabled and not previous and not self.ask_confirmation(
            self.tr("Enable automatic mode?"),
            self.tr(
                "Automatic mode only reduces the working sets of large, non-Windows processes when memory usage reaches your alert threshold. It never closes applications, and may make them temporarily slower. Continue?"
            ),
            parent=self.root,
        ):
            self.mode_var.set("manual")
            return
        self.settings["auto_optimize"] = enabled
        try:
            self.write_settings(self.settings)
        except OSError as error:
            self.settings["auto_optimize"] = previous
            self.mode_var.set("automatic" if previous else "manual")
            messagebox.showerror(
                self.tr(APP_NAME),
                self.tr("Could not save settings.\n\n{error}", error=error),
                parent=self.root,
            )
            return
        self.update_optimization_mode_controls()
        self.auto_optimize_needs_initial_run = enabled
        self.refresh_data(force_auto=enabled)

    def update_optimization_mode_controls(self):
        enabled = self.settings["auto_optimize"]
        self.mode_var.set("automatic" if enabled else "manual")
        self.optimize_button.configure(
            state="normal",
            text=self.tr("Optimize now" if enabled else "Reduce selected memory"),
        )
        self.mode_description.config(
            text=self.tr(
                "Automatic mode starts with one safe pass, then runs above the alert threshold at most once per minute."
                if enabled
                else "Select processes below, or let MemCleaner help when memory use is high."
            )
        )
        self.auto_status_label.config(
            text=self.tr(
                "Automatic mode enabled. Optimization runs only when memory usage is high."
                if enabled
                else "Automatic mode disabled."
            )
        )

    def activate_optimization(self):
        if (
            self.settings["auto_optimize"]
            or self.mode_var.get() == "automatic"
        ):
            self.settings["auto_optimize"] = True
            self.auto_optimize_needs_initial_run = False
            self.refresh_data(force_auto=True)
        else:
            self.optimize_selected()

    def refresh_data(self, force_auto=False):
        try:
            memory = get_memory_status()
            processes = list_processes(
                hide_windows=self.settings["hide_windows_processes"]
            )
        except OSError as error:
            self.header_status.config(
                text=f"●  {self.tr('System query error')}", fg=self.WARNING_TEXT
            )
            messagebox.showerror(
                self.tr(APP_NAME),
                self.tr("Could not read the system memory.\n\n{error}", error=error),
                parent=self.root,
            )
            return

        self.process_records = {process["pid"]: process for process in processes}
        self.usage_label.config(text=f"{memory['percent']}%")
        self.memory_bar["value"] = memory["percent"]
        self.memory_bar.configure(
            style="Warning.Horizontal.TProgressbar"
            if memory["percent"] >= self.settings["warning_threshold"]
            else "Horizontal.TProgressbar"
        )
        self.ram_detail.config(
            text=f"{format_bytes(memory['used'])} {self.tr('used of')} {format_bytes(memory['total'])}"
        )
        self.ram_available.config(
            text=f"{self.tr('Available:')} {format_bytes(memory['available'])}"
        )
        if memory["percent"] >= self.settings["warning_threshold"]:
            self.header_status.config(
                text=f"●  {self.tr('High memory usage')}", fg=self.WARNING_TEXT
            )
        else:
            self.header_status.config(
                text=f"●  {self.tr('Monitoring your system')}", fg=self.OK_TEXT
            )

        self.process_table.delete(*self.process_table.get_children())
        for index, process in enumerate(processes):
            self.process_table.insert(
                "",
                "end",
                iid=str(process["pid"]),
                values=(
                    process["name"],
                    process["pid"],
                    format_bytes(process["working_set"]),
                ),
                tags=("even" if index % 2 == 0 else "odd",),
            )
        current_time = self.root.tk.call(
            "clock", "format", "now", "-format", "%H:%M:%S"
        )
        self.updated_label.config(
            text=self.tr("Updated at {time}", time=current_time)
        )
        if self.settings["auto_optimize"]:
            if force_auto or self.auto_optimize_needs_initial_run:
                self.auto_optimize(processes, force=True)
                self.auto_optimize_needs_initial_run = False
            elif memory["percent"] >= self.settings["warning_threshold"]:
                self.auto_optimize(processes)
            else:
                self.auto_status_label.config(
                    text=self.tr(
                        "Waiting for memory usage to reach {threshold}% (current: {usage}%).",
                        threshold=self.settings["warning_threshold"],
                        usage=memory["percent"],
                    )
                )
        self.schedule_refresh()

    def schedule_refresh(self):
        if self.refresh_job is not None:
            self.root.after_cancel(self.refresh_job)
            self.refresh_job = None
        if self.settings["auto_refresh"] or self.settings["auto_optimize"]:
            self.refresh_job = self.root.after(
                self.settings["refresh_seconds"] * 1000, self.refresh_data
            )

    def auto_optimize(self, processes, force=False):
        if self.optimization_state is not None:
            self.auto_status_label.config(
                text=self.tr("Optimization is already in progress.")
            )
            return
        now = time.monotonic()
        if (
            not force
            and now - self.auto_optimize_last_run < AUTO_OPTIMIZE_COOLDOWN
        ):
            remaining = max(
                1,
                int(
                    AUTO_OPTIMIZE_COOLDOWN
                    - (now - self.auto_optimize_last_run)
                ),
            )
            self.auto_status_label.config(
                text=self.tr(
                    "Next automatic cleanup in {seconds} sec.", seconds=remaining
                )
            )
            return
        candidates = select_auto_candidates(processes, os.getpid())
        if not candidates:
            self.auto_status_label.config(
                text=self.tr(
                    "No eligible non-Windows process currently meets the minimum memory threshold."
                )
            )
            return
        if self.start_optimization(
            [process["pid"] for process in candidates], automatic=True
        ):
            self.auto_optimize_last_run = now

    def start_optimization(self, pids, automatic=False, skipped_names=()):
        if self.optimization_state is not None:
            self.auto_status_label.config(
                text=self.tr("Optimization is already in progress.")
            )
            return False
        pids = list(pids)
        if not pids:
            return False
        if self.optimization_hide_job is not None:
            self.root.after_cancel(self.optimization_hide_job)
            self.optimization_hide_job = None

        self.optimization_state = {
            "pids": pids,
            "position": 0,
            "succeeded": 0,
            "failed": [],
            "automatic": automatic,
            "skipped_names": list(skipped_names),
        }
        self.optimization_progress.configure(maximum=len(pids), value=0)
        self.optimization_progress_label.config(
            text=self.tr("Starting optimization...")
        )
        self.optimization_progress_container.pack(
            fill="x", before=self.auto_status_label, pady=(8, 0)
        )
        self.optimize_button.configure(state="disabled")
        if automatic:
            self.auto_status_label.config(
                text=self.tr("Automatic optimization is running.")
            )
        delay = (
            AUTO_OPTIMIZATION_STEP_DELAY_MS
            if automatic
            else MANUAL_OPTIMIZATION_STEP_DELAY_MS
        )
        self.optimization_job = self.root.after(
            delay, self.run_next_optimization_step
        )
        return True

    def run_next_optimization_step(self):
        self.optimization_job = None
        state = self.optimization_state
        if state is None:
            return

        position = state["position"]
        pid = state["pids"][position]
        succeeded, error_code = reduce_working_set(pid)
        if succeeded:
            state["succeeded"] += 1
        else:
            state["failed"].append(
                f"PID {pid}: {ctypes.FormatError(error_code).strip()}"
            )
        state["position"] += 1
        self.optimization_progress.configure(value=state["position"])
        self.optimization_progress_label.config(
            text=self.tr(
                "Optimizing process {current} of {total}...",
                current=state["position"],
                total=len(state["pids"]),
            )
        )

        if state["position"] == len(state["pids"]):
            self.optimization_job = self.root.after(
                200, self.finish_optimization
            )
            return
        delay = (
            AUTO_OPTIMIZATION_STEP_DELAY_MS
            if state["automatic"]
            else MANUAL_OPTIMIZATION_STEP_DELAY_MS
        )
        self.optimization_job = self.root.after(
            delay, self.run_next_optimization_step
        )

    def finish_optimization(self):
        state = self.optimization_state
        self.optimization_job = None
        if state is None:
            return
        self.optimization_state = None
        self.optimize_button.configure(state="normal")
        total = len(state["pids"])
        self.optimization_progress.configure(value=total)
        self.optimization_progress_label.config(
            text=self.tr(
                "Optimization complete: {succeeded} of {total} process(es) succeeded.",
                succeeded=state["succeeded"],
                total=total,
            )
        )
        self.refresh_data()

        failures = state["failed"]
        if state["automatic"]:
            if failures:
                status = self.tr(
                    "Automatic optimization skipped {failed} process(es): {reason}",
                    failed=len(failures),
                    reason=failures[0],
                )
            else:
                status = self.tr(
                    "Automatic optimization requested for {count} process(es); {failed} could not be processed.",
                    count=state["succeeded"],
                    failed=0,
                )
            self.auto_status_label.config(text=status)
        elif failures:
            messagebox.showwarning(
                self.tr(APP_NAME),
                self.tr(
                    "Completed for {succeeded} process(es); {failed} could not be processed.\n\n{details}",
                    succeeded=state["succeeded"],
                    failed=len(failures),
                    details="\n".join(failures[:8]),
                ),
                parent=self.root,
            )
        else:
            result = self.tr(
                "Request sent to {count} process(es). Available memory may not increase immediately.",
                count=state["succeeded"],
            )
            if state["skipped_names"]:
                result += "\n\n" + self.tr(
                    "Windows system processes are protected and were skipped: {names}",
                    names=", ".join(state["skipped_names"]),
                )
            messagebox.showinfo(self.tr(APP_NAME), result, parent=self.root)

        self.optimization_hide_job = self.root.after(
            3000, self.hide_optimization_progress
        )

    def hide_optimization_progress(self):
        self.optimization_hide_job = None
        self.optimization_progress_container.pack_forget()
        self.optimization_progress.configure(value=0)
        self.optimization_progress_label.config(text="")

    def optimize_selected(self):
        if (
            self.settings["auto_optimize"]
            or self.mode_var.get() == "automatic"
        ):
            self.activate_optimization()
            return
        selected = self.process_table.selection()
        if not selected:
            messagebox.showinfo(
                self.tr(APP_NAME),
                self.tr("Select at least one process from the list."),
                parent=self.root,
            )
            return
        pids = [int(item) for item in selected]
        if os.getpid() in pids:
            messagebox.showwarning(
                self.tr(APP_NAME),
                self.tr(
                    "MemCleaner cannot optimize itself. Remove it from the selection."
                ),
                parent=self.root,
            )
            return
        safe_pids = [
            pid
            for pid in pids
            if not self.process_records.get(pid, {}).get("is_windows", True)
        ]
        if not safe_pids:
            messagebox.showwarning(
                self.tr(APP_NAME),
                self.tr(
                    "Windows system processes are protected and were skipped: {names}",
                    names=", ".join(
                        self.process_records.get(pid, {}).get("name", str(pid))
                        for pid in pids
                    ),
                ),
                parent=self.root,
            )
            return
        if self.settings["confirm_optimization"] and not self.ask_confirmation(
            self.tr(APP_NAME),
            self.tr(
                "Reduce the working set of {count} selected process(es)?\n\nThis does not close applications. They may temporarily slow down when accessing data again; Windows already manages memory automatically.",
                count=len(safe_pids),
            ),
            parent=self.root,
        ):
            return

        skipped_names = [
            self.process_records.get(pid, {}).get("name", str(pid))
            for pid in pids
            if pid not in safe_pids
        ]
        self.start_optimization(
            safe_pids, automatic=False, skipped_names=skipped_names
        )

    def on_close(self):
        if self.refresh_job is not None:
            self.root.after_cancel(self.refresh_job)
        if self.optimization_job is not None:
            self.root.after_cancel(self.optimization_job)
        if self.optimization_hide_job is not None:
            self.root.after_cancel(self.optimization_hide_job)
        self.root.destroy()


def main():
    if sys.platform != "win32":
        raise SystemExit("O MemCleaner requer o Windows.")
    root = tk.Tk()
    MemCleanerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
