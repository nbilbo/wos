# default.
import tkinter as tk
from pathlib import Path
from tkinter import filedialog
from tkinter import messagebox
from typing import Dict
from typing import List
from typing import Optional
from typing import Tuple

# third party.
import ttkbootstrap as ttk
from PIL import Image
from PIL import ImageTk

# local.
from app.settings import Settings
from app.languages.language import Language


HOME_DIR = Path('.')
ASSETS_DIR = HOME_DIR / 'assets'
ICONS_DIR = ASSETS_DIR / 'icons'
CLASS_ICONS_DIR = ASSETS_DIR / 'class-icons'
IMAGES_DIR = ASSETS_DIR / 'images'

DARK_ICON = ICONS_DIR / 'dark.png'
LIGHT_ICON = ICONS_DIR / 'light.png'
ZOOM_IN_ICON = ICONS_DIR / 'zoom-in.png'
ZOOM_OUT_ICON = ICONS_DIR / 'zoom-out.png'
PORTUGUESE_ICON = ICONS_DIR / 'portuguese.png'
ENGLISH_ICON = ICONS_DIR / 'english.png'
SPANISH_ICON = ICONS_DIR / 'spanish.png'
ABOUT_ICON = ICONS_DIR / 'about.png'
HOME_ICON = ICONS_DIR / 'home.png'
METER_ICON = ICONS_DIR / 'meter.png'
LOCATION_ICON = ICONS_DIR / 'location.png'
CHAT_ICON = ICONS_DIR / 'chat.png'
PAYLOAD_ICON = ICONS_DIR / 'payload.png'
SEARCH_ICON = ICONS_DIR / 'search.png'
DAMAGE_ICON = ICONS_DIR / 'damage.png'
HEALING_ICON = ICONS_DIR / 'healing.png'
RECEIVED_ICON = ICONS_DIR / 'received.png'
RESET_ICON = ICONS_DIR / 'reset.png'
CLEAR_ICON = ICONS_DIR / 'clear.png'
EXPORT_ICON = ICONS_DIR / 'export.png'
MEMORY_ICON = ICONS_DIR / 'memory.png'
FOLDER_ICON = ICONS_DIR / 'folder.png'
CONFIRM_ICON = ICONS_DIR / 'confirm.png'
EDIT_ICON = ICONS_DIR / 'edit.png'
QUESTION_ICON = ICONS_DIR / 'question.png'
WOS_IMG = IMAGES_DIR / 'wos.png'

PALADIN_ICON = CLASS_ICONS_DIR / 'paladin.png'
PRIEST_ICON = CLASS_ICONS_DIR / 'priest.png'
MAGE_ICON = CLASS_ICONS_DIR / 'mage.png'
SEKKER_ICON = CLASS_ICONS_DIR / 'sekker.png'
TEMPLAR_ICON = CLASS_ICONS_DIR / 'templar.png'

BARBARIAN_ICON = CLASS_ICONS_DIR / 'barbarian.png'
ROGUE_ICON = CLASS_ICONS_DIR / 'rogue.png'
SHAMAN_ICON = CLASS_ICONS_DIR / 'shaman.png'
HUNTER_ICON = CLASS_ICONS_DIR / 'hunter.png'
CHIEFTAIN_ICON = CLASS_ICONS_DIR / 'chieftain.png'

BLADE_DANCER_ICON = CLASS_ICONS_DIR / 'blade-dancer.png'
RANGER_ICON = CLASS_ICONS_DIR / 'ranger.png'
DRUID_ICON = CLASS_ICONS_DIR / 'druid.png'
WARDEN_ICON = CLASS_ICONS_DIR / 'warden.png'
BEAST_MASTER_ICON = CLASS_ICONS_DIR / 'beast-master.png'

DEATH_KNIGHT_ICON = CLASS_ICONS_DIR / 'death-knight.png'
NECROMANCER_ICON = CLASS_ICONS_DIR / 'necromancer.png'
WARLOCK_ICON = CLASS_ICONS_DIR / 'warlock.png'
CHARMER_ICON = CLASS_ICONS_DIR / 'charmer.png'
REAPER_ICON = CLASS_ICONS_DIR / 'reaper.png'


def image_tk(path: Path, size: Tuple[int, int] = None) -> ImageTk.PhotoImage:
    """Creates an image suitable for use with tkinter.

    Args:
        path: Path to the image.
        size: Size to which the image will be resized.

    Returns:
        The created image.
    """
    image = Image.open(path)

    if size is not None:
        image = image.resize(size)

    photo_image = ImageTk.PhotoImage(image)

    return photo_image


def resize_icon(icon: ImageTk.PhotoImage, size: Tuple[int, int]) -> ImageTk.PhotoImage:
    """Resize an icon suitable for use with tkinter.

    Args:
        icon: Icon that will be resized.
        size: Size to which the image will be resized.

    Returns:
        The created image.
    """
    image = ImageTk.getimage(icon)
    image = image.resize(size)

    return ImageTk.PhotoImage(image)


class MenuBar(ttk.Menu):
    """Represents the application's menu bar.

    Widgets commonly found at top of an application, such as:
    file, help, etc.
    """
    def __init__(self, master: tk.Misc, language: Language) -> None:
        """Initializes the menu bar.

        Args:
            master: Parent widget.
            language: Language configuration.
        """
        super().__init__(master)
        self.configure(tearoff=0)

        self.file_menu = ttk.Menu(self)
        self.help_menu = ttk.Menu(self)
        
        self.add_cascade(label=language.get('file'), menu=self.file_menu)
        self.file_menu_index = self.index('end')

        self.add_cascade(label=language.get('help'), menu=self.help_menu)
        self.help_menu_index = self.index('end')

        self.help_menu.add_command(label=language.get('about'))
        self.about_menu_index = self.help_menu.index('end')


class ToolBar(ttk.Frame):
    """Represents the application's toolbar.

    Display quick-access tool suck as:
    zoom, theme, and language.
    """
    def __init__(self, master: tk.Misc, language: Language) -> None:
        """Initializes the tool bar.

        Args:
            master: Parent widget.
            language: Language configuration.
        """
        super().__init__(master)
        self.icon_size = (30, 30)
        self.dark_icon = image_tk(DARK_ICON, self.icon_size)
        self.light_icon = image_tk(LIGHT_ICON, self.icon_size)
        self.zoom_in_icon = image_tk(ZOOM_IN_ICON, self.icon_size)
        self.zoom_out_icon = image_tk(ZOOM_OUT_ICON, self.icon_size)
        self.portuguese_icon = image_tk(PORTUGUESE_ICON, self.icon_size)
        self.english_icon = image_tk(ENGLISH_ICON, self.icon_size)
        self.spanish_icon = image_tk(SPANISH_ICON, self.icon_size)

        self.dark_theme_button = ttk.Button(self)
        self.dark_theme_button.configure(image=self.dark_icon, compound=None)
        self.dark_theme_button.configure(text=language.get('dark'))
        self.dark_theme_button.pack(side=tk.RIGHT)

        self.light_theme_button = ttk.Button(self)
        self.light_theme_button.configure(image=self.light_icon, compound=None)
        self.light_theme_button.configure(text=language.get('light'))
        self.light_theme_button.pack(side=tk.RIGHT)

        self.zoom_in_button = ttk.Button(self)
        self.zoom_in_button.configure(image=self.zoom_in_icon)
        self.zoom_in_button.configure(text=language.get('zoom-in'))
        self.zoom_in_button.pack(side=tk.RIGHT)

        self.zoom_out_button = ttk.Button(self)
        self.zoom_out_button.configure(image=self.zoom_out_icon)
        self.zoom_out_button.configure(text=language.get('zoom-out'))
        self.zoom_out_button.pack(side=tk.RIGHT)

        self.english_button = ttk.Button(self)
        self.english_button.configure(image=self.english_icon, compound=None)
        self.english_button.configure(text=language.get('english'))
        self.english_button.pack(side=tk.LEFT)

        self.portuguese_button = ttk.Button(self)
        self.portuguese_button.configure(image=self.portuguese_icon, compound=None)
        self.portuguese_button.configure(text=language.get('portuguese'))
        self.portuguese_button.pack(side=tk.LEFT)

        self.spanish_button = ttk.Button(self)
        self.spanish_button.configure(image=self.spanish_icon, compound=None)
        self.spanish_button.configure(text=language.get('spanish'))
        self.spanish_button.pack(side=tk.LEFT)


class NavBar(ttk.Frame):
    """Represents the application's navigation bar.

    Display buttons for navigating between pages, such:
    Meter, Location, and Chat.
    """
    def __init__(self, master: tk.Misc, language: Language) -> None:
        """Initializes the navigation bar.

        Args:
            master: Parent widget.
            language: Language configuration.
        """
        super().__init__(master)
        self.icon_size = (40, 40)
        self.home_icon = image_tk(HOME_ICON, self.icon_size)
        self.meter_icon = image_tk(METER_ICON, self.icon_size)
        self.location_icon = image_tk(LOCATION_ICON, self.icon_size)
        self.chat_icon = image_tk(CHAT_ICON, self.icon_size)
        self.payload_icon = image_tk(PAYLOAD_ICON, self.icon_size)

        self.home_button = ttk.Button(self)
        self.home_button.configure(image=self.home_icon, compound=tk.TOP)
        self.home_button.configure(text=language.get('home'))
        self.home_button.pack(side=tk.LEFT, fill=tk.X, expand=tk.YES)

        self.meter_button = ttk.Button(self)
        self.meter_button.configure(image=self.meter_icon, compound=tk.TOP)
        self.meter_button.configure(text=language.get('meter'))
        self.meter_button.pack(side=tk.LEFT, fill=tk.X, expand=tk.YES)

        self.location_button = ttk.Button(self)
        self.location_button.configure(image=self.location_icon, compound=tk.TOP)
        self.location_button.configure(text=language.get('location'))
        self.location_button.pack(side=tk.LEFT, fill=tk.X, expand=tk.YES)

        self.chat_button = ttk.Button(self)
        self.chat_button.configure(image=self.chat_icon, compound=tk.TOP)
        self.chat_button.configure(text=language.get('chat'))
        self.chat_button.pack(side=tk.LEFT, fill=tk.X, expand=tk.YES)

        self.payload_button = ttk.Button(self)
        self.payload_button.configure(image=self.payload_icon, compound=tk.TOP)
        self.payload_button.configure(text=language.get('payload'))
        self.payload_button.pack(side=tk.LEFT, fill=tk.X, expand=tk.YES)


class Footer(ttk.Frame):
    """Represents the application's footer.

    Display information in the position furthest down, such as:
    credits.
    """
    def __init__(self, master: tk.Misc, language: Language) -> None:
        """Initializes the footer.

        Args:
            master: Parent widget.
            language: Language configuration.
        """
        super().__init__(master)

        self.copyright_label = ttk.Label(self)
        self.copyright_label.configure(anchor=tk.CENTER)
        self.copyright_label.configure(text=language.get('copyright'))
        self.copyright_label.pack(side=tk.TOP, fill=tk.X)


class AboutTopLevel(ttk.Toplevel):
    """Represents the window used to display about
    the application purpose.
    """
    def __init__(self, master: tk.Misc, language: Language) -> None:
        """Initializes the about top level.

        Args:
            master: Parent widget.
            language: Language configuration.
        """
        super().__init__(master)
        self.title(language.get('wos - about'))
        self.configure(padx=10, pady=10)

        self.about_img = image_tk(WOS_IMG, (200, 200))
        self.about_label = ttk.Label(self, image=self.about_img)
        self.about_label.pack(side=tk.TOP)

        self.message_zero_label = ttk.Label(self)
        self.message_zero_label.configure(anchor=tk.CENTER)
        self.message_zero_label.configure(text=language.get('about-message-zero'))
        self.message_zero_label.pack(side=tk.TOP, fill=tk.X)

        self.message_one_label = ttk.Label(self)
        self.message_one_label.configure(anchor=tk.CENTER)
        self.message_one_label.configure(text=language.get('about-message-one'))
        self.message_one_label.pack(side=tk.TOP, fill=tk.X)

        self.message_two_label = ttk.Label(self)
        self.message_two_label.configure(anchor=tk.CENTER)
        self.message_two_label.configure(text=language.get('about-message-two'))
        self.message_two_label.pack(side=tk.TOP, fill=tk.X)
        
        self.close_button = ttk.Button(self)
        self.close_button.configure(text=language.get('close'))
        self.close_button.pack(side=tk.BOTTOM, fill=tk.X)


class ExportTopLevel(ttk.Toplevel):
    """Represents the window used by the user 
    to choose the path where the export will be saved.
    """
    def __init__(self, master: tk.Misc, language: Language) -> None:
        """initializes the export top level.

        args:
            master: parent widget.
            language: language configuration.
        """
        super().__init__(master)
        self.folder_icon = image_tk(FOLDER_ICON, (32, 32))
        self.confirm_icon = image_tk(CONFIRM_ICON, (32, 32))

        self.title(language.get('wos - export'))
        self.configure(padx=10, pady=10)

        frame = ttk.Frame(self)
        frame.pack(side=tk.TOP, fill=tk.X, pady=10)

        self.label_path = ttk.Label(frame)
        self.label_path.configure(text=language.get('folder'))
        self.label_path.pack(side=tk.LEFT, fill=tk.X)

        self.directory_entry = ttk.Entry(frame)
        self.directory_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=tk.YES, padx=10)

        self.directory_button = ttk.Button(frame)
        self.directory_button.configure(image=self.folder_icon)
        self.directory_button.pack(side=tk.LEFT, fill=tk.X)

        self.confirm_button = ttk.Button(self, bootstyle='outline-success')
        self.confirm_button.configure(text=language.get('confirm'))
        self.confirm_button.pack(side=tk.BOTTOM, fill=tk.X)


class EditTopLevel(ttk.Toplevel):
    """Represents the window used by the user 
    to edit player informations.
    """
    def __init__(self, master: tk.Misc, language: Language, id_: str, name: str, class_: str, classes: List[str]) -> None:
        """initializes the edit top level.

        args:
            master: parent widget.
            language: language configuration.
        """
        super().__init__(master)
        self.configure(padx=10, pady=10)
        self.title(language.get('wos - edit'))

        title_label = ttk.Label(self)
        title_label.configure(anchor=tk.CENTER)
        title_label.configure(text=language.get('edit player informations'))
        title_label.pack(side=tk.TOP, fill=tk.X)
        
        id_frame = ttk.Frame(self)
        id_frame.pack(side=tk.TOP, fill=tk.X, pady=10)

        id_label = ttk.Label(id_frame)
        id_label.configure(anchor=tk.CENTER)
        id_label.configure(text=language.get('id'))
        id_label.pack(side=tk.TOP, fill=tk.X, expand=tk.YES)

        self.id_entry = ttk.Entry(id_frame)
        self.id_entry.insert(tk.END, id_)
        self.id_entry.pack(side=tk.TOP, fill=tk.X, expand=tk.YES)

        name_frame = ttk.Frame(self)
        name_frame.pack(side=tk.TOP, fill=tk.X, pady=10)

        name_label = ttk.Label(name_frame)
        name_label.configure(anchor=tk.CENTER)
        name_label.configure(text=language.get('name'))
        name_label.pack(side=tk.TOP, fill=tk.X, expand=tk.YES)

        self.name_entry = ttk.Entry(name_frame)
        self.name_entry.insert(tk.END, name)
        self.name_entry.pack(side=tk.TOP, fill=tk.X, expand=tk.YES)

        class_frame = ttk.Frame(self)
        class_frame.pack(side=tk.TOP, fill=tk.X, pady=10)

        class_label = ttk.Label(class_frame)
        class_label.configure(anchor=tk.CENTER)
        class_label.configure(text=language.get('class'))
        class_label.pack(side=tk.TOP, fill=tk.X)

        self.class_variable = ttk.StringVar()
        self.class_variable.set(class_)

        self.class_combobox = ttk.Combobox(class_frame, textvariable=self.class_variable, values=classes)
        self.class_combobox.pack(side=tk.TOP, fill=tk.X)
        
        self.save_button = ttk.Button(self)
        self.save_button.configure(text=language.get('save'))
        self.save_button.configure(bootstyle='outline-success')
        self.save_button.pack(side=tk.BOTTOM, fill=tk.X)


class HomePage(ttk.Frame):
    """Represents the home page of the application.

    The idea is to display a welcome message and
    advice on visiting the others features.

    Its currently not being used.
    """
    def __init__(self, master: tk.Misc, language: Language) -> None:
        """Initializes the home page.

        Args:
            master: Parent widget.
            language: Language configuration.
        """
        super().__init__(master)
        ttk.Label(self, text='home page').pack()


class PayloadPage(ttk.Frame):
    """Represents the payload page of the application.

    The idea is to display the payloads sent by the game.
    Information such tag, size, bytes, etc.

    Its currently not being used.
    """
 
    def __init__(self, master: tk.Misc, language: Language) -> None:
        """Initializes the payload page.

        Args:
            master: Parent widget.
            language: Language configuration.
        """
        super().__init__(master)
        ttk.Label(self, text='payload page').pack()


class ChatPage(ttk.Frame):
    """Represents the chat page of the application.

    This page displays captured chat messages and 
    provides keyword-based search functionality.
    """
    def __init__(self, master: tk.Misc, language: Language) -> None:
        """Initializes the chat page.

        Args:
            master: Parent widget.
            language: Language configuration.
        """
        super().__init__(master)
        self.icon_size = (30, 30)
        self.search_icon = image_tk(SEARCH_ICON, self.icon_size)
        self.clear_icon = image_tk(CLEAR_ICON, self.icon_size)

        keyword_frame = ttk.Frame(self)
        keyword_frame.pack(side=tk.TOP, fill=tk.X)

        self.keyword_label = ttk.Label(keyword_frame)
        self.keyword_label.configure(text=language.get('keyword'))
        self.keyword_label.pack(side=tk.LEFT, expand=tk.YES)

        self.keyword_entry = ttk.Entry(keyword_frame)
        self.keyword_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=tk.YES)
        
        self.search_button = ttk.Button(keyword_frame)
        self.search_button.configure(image=self.search_icon, compound=tk.RIGHT)
        self.search_button.configure(text=language.get('search'))
        self.search_button.pack(side=tk.LEFT, fill=tk.X, expand=tk.YES)

        frame = ttk.Frame(self)
        frame.pack(side=tk.TOP, fill=tk.BOTH, expand=tk.YES)
        frame.pack_propagate(False)

        paned = ttk.Panedwindow(frame, orient=tk.HORIZONTAL)
        paned.pack(side=tk.TOP, fill=tk.BOTH, expand=tk.YES)

        columns = ('id', 'name', 'message', 'time')
        displaycolumns = ('name', 'message', 'time')
        self.treeview = ttk.Treeview(paned, columns=columns, displaycolumns=displaycolumns, show='headings')
        self.treeview.heading('id', text=language.get('id'))
        self.treeview.heading('name', text=language.get('name'))
        self.treeview.heading('message', text=language.get('message'))
        self.treeview.heading('time', text=language.get('time'))
        self.treeview.column('id', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('name', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('message', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('time', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        paned.add(self.treeview, weight=4)

        self.text = ttk.Text(paned, width=20)
        paned.add(self.text, weight=1)

        self.clear_button = ttk.Button(self)
        self.clear_button.configure(image=self.clear_icon, compound=tk.RIGHT)
        self.clear_button.configure(text=language.get('clear'))
        self.clear_button.pack(side=tk.TOP, fill=tk.X)


class MeterPage(ttk.Frame):
    """Represents the meter page of the application.

    This page displays sub pages such as:
    damage, healing, and received.
    """
    def __init__(self, master: tk.Misc, language: Language) -> None:
        """Initializes the meter page.

        Args:
            master: Parent widget.
            language: Language configuration.
        """
        super().__init__(master)
        self.icon_size = (30, 30)
        self.damage_icon = image_tk(DAMAGE_ICON, self.icon_size)
        self.healing_icon = image_tk(HEALING_ICON, self.icon_size)
        self.received_icon = image_tk(RECEIVED_ICON, self.icon_size)
        self.reset_icon = image_tk(RESET_ICON, self.icon_size)
        self.export_icon = image_tk(EXPORT_ICON, self.icon_size)
        self.edit_icon = image_tk(EDIT_ICON, self.icon_size)

        frame = ttk.Frame(self)
        frame.pack(side=tk.TOP, fill=tk.BOTH, expand=tk.YES)
        frame.pack_propagate(False)

        self.notebook = ttk.Notebook(frame)
        self.notebook.pack(side=tk.TOP, fill=tk.BOTH, expand=tk.YES)

        self.damage_page = DamagePage(self.notebook, language)
        self.healing_page = HealingPage(self.notebook, language)
        self.received_page = ReceivedPage(self.notebook, language)

        self.notebook.add(self.damage_page, text=language.get('damage'), image=self.damage_icon, compound=tk.TOP)
        self.notebook.add(self.healing_page, text=language.get('healing'), image=self.healing_icon, compound=tk.TOP)
        self.notebook.add(self.received_page, text=language.get('received'), image=self.received_icon, compound=tk.TOP)

        button_frame = ttk.Frame(self)
        button_frame.pack(side=tk.TOP, fill=tk.X)

        self.reset_button = ttk.Button(button_frame)
        self.reset_button.configure(image=self.reset_icon, compound=tk.LEFT)
        self.reset_button.configure(text=language.get('reset'))
        self.reset_button.pack(side=tk.LEFT, fill=tk.X, expand=tk.YES)

        self.edit_button = ttk.Button(button_frame)
        self.edit_button.configure(image=self.edit_icon, compound=tk.LEFT)
        self.edit_button.configure(text=language.get('edit player'))
        self.edit_button.pack(side=tk.LEFT, fill=tk.X, expand=tk.YES)

        self.export_button = ttk.Button(button_frame)
        self.export_button.configure(image=self.export_icon, compound=tk.LEFT)
        self.export_button.configure(text=language.get('export'))
        self.export_button.pack(side=tk.LEFT, fill=tk.X, expand=tk.YES)


class LocationPage(ttk.Frame):
    """Represents the location page of the application.

    This page display players captured at the same location.
    Information such as id, name, and class will also be available.
    """
    def __init__(self, master: tk.Misc, language: Language) -> None:
        """Initializes the location page.

        Args:
            master: Parent widget.
            language: Language configuration.
        """
        super().__init__(master)

        header_frame = ttk.Frame(self) 
        header_frame.pack(side=tk.TOP, fill=tk.X)
        
        total_frame = ttk.Frame(header_frame)
        total_frame.pack(side=tk.LEFT, fill=tk.X, expand=tk.YES)
        
        self.total_length_label = ttk.Label(total_frame)
        self.total_length_label.configure(anchor=tk.CENTER)
        self.total_length_label.configure(text=language.get('total'))
        self.total_length_label.pack(side=tk.TOP, fill=tk.X)

        self.total_length_value_label = ttk.Label(total_frame)
        self.total_length_value_label.configure(text='0')
        self.total_length_value_label.configure(anchor=tk.CENTER)
        self.total_length_value_label.pack(side=tk.TOP, fill=tk.X)
        
        scrolled = ttk.Frame(self)
        scrolled.pack(side=tk.TOP, fill=tk.BOTH, expand=tk.YES)

        horizontal_scrollbar = ttk.Scrollbar(scrolled, orient=tk.HORIZONTAL)
        vertical_scrollbar = ttk.Scrollbar(scrolled, orient=tk.VERTICAL)
        
        columns = ('id', 'name', 'class', 'minion', 'buffs')
        displaycolumns = ('name', 'class', 'minion', 'buffs')
        self.treeview = ttk.Treeview(scrolled, columns=columns, displaycolumns=displaycolumns, show='tree headings')

        self.treeview.heading('id', text=language.get('id'))
        self.treeview.heading('name', text=language.get('name'))
        self.treeview.heading('class', text=language.get('class'))
        self.treeview.heading('minion', text=language.get('minion'))
        self.treeview.heading('buffs', text=language.get('buffs'))

        self.treeview.column('#0', width=50, minwidth=50, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('id', width=50, minwidth=50, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('name', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('class', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('minion', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('buffs', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)

        self.treeview.configure(yscrollcommand=vertical_scrollbar.set)
        self.treeview.configure(xscrollcommand=horizontal_scrollbar.set)

        horizontal_scrollbar.configure(command=self.treeview.xview)
        vertical_scrollbar.configure(command=self.treeview.yview)

        horizontal_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.treeview.pack(side=tk.LEFT, fill=tk.BOTH, expand=tk.YES)
        vertical_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)


class DamagePage(ttk.Frame):
    """Represents the damage page of the application.

    This page display players damage at the same location.
    Information such as rank, id, name, and class will also be available.
    """
    def __init__(self, master: tk.Misc, language: Language) -> None:
        """Initializes the damage page.

        Args:
            master: Parent widget.
            language: Language configuration.
        """
        super().__init__(master)
        container = ttk.Frame(self)
        container.pack(side=tk.TOP, fill=tk.BOTH, expand=tk.YES)
        
        columns = ('rank', 'id', 'name', 'class', 'damage')
        displaycolumns = ('rank', 'name', 'class', 'damage')
        self.treeview = ttk.Treeview(container, columns=columns, displaycolumns=displaycolumns, show='tree headings')
        self.treeview.heading('rank', text=language.get('rank'))
        self.treeview.heading('id', text=language.get('id'))
        self.treeview.heading('name', text=language.get('name'))
        self.treeview.heading('class', text=language.get('class'))
        self.treeview.heading('damage', text=language.get('damage'))
        self.treeview.column('#0', width=50, minwidth=50, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('rank', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('id', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('name', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('class', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('damage', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.pack(side=tk.LEFT, fill=tk.BOTH, expand=tk.YES)

        vertical_scrollbar = ttk.Scrollbar(container, orient=tk.VERTICAL)
        vertical_scrollbar.configure(command=self.treeview.yview)
        vertical_scrollbar.pack(side=tk.LEFT, fill=tk.Y)
        self.treeview.configure(yscrollcommand=vertical_scrollbar.set)


class HealingPage(ttk.Frame):
    """Represents the healing page of the application.

    This page display players healing at the same location.
    Information such as rank, id, name, and class will also be available.
    """
    def __init__(self, master: tk.Misc, language: Language) -> None:
        """Initializes the healing page.

        Args:
            master: Parent widget.
            language: Language configuration.
        """
        super().__init__(master)

        container = ttk.Frame(self)
        container.pack(side=tk.TOP, fill=tk.BOTH, expand=tk.YES)
        
        columns = ('rank', 'id', 'name', 'class', 'healing')
        displaycolumns = ('rank', 'name', 'class', 'healing')
        
        self.treeview = ttk.Treeview(container, columns=columns, displaycolumns=displaycolumns, show='tree headings')
        self.treeview.heading('rank', text=language.get('rank'))
        self.treeview.heading('id', text=language.get('id'))
        self.treeview.heading('name', text=language.get('name'))
        self.treeview.heading('class', text=language.get('class'))
        self.treeview.heading('healing', text=language.get('healing'))
        self.treeview.column('#0', width=50, minwidth=50, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('rank', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('id', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('name', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('class', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('healing', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.pack(side=tk.LEFT, fill=tk.BOTH, expand=tk.YES)

        vertical_scrollbar = ttk.Scrollbar(container, orient=tk.VERTICAL)
        vertical_scrollbar.configure(command=self.treeview.yview)
        vertical_scrollbar.pack(side=tk.LEFT, fill=tk.Y)
        self.treeview.configure(yscrollcommand=vertical_scrollbar.set)


class ReceivedPage(ttk.Frame):
    """Represents the received page of the application.

    This page display players received at the same location.
    Information such as rank, id, name, and class will also be available.
    """
    def __init__(self, master: tk.Misc, language: Language) -> None:
        """Initializes the received page.

        Args:
            master: Parent widget.
            language: Language configuration.
        """
        super().__init__(master)
        container = ttk.Frame(self)
        container.pack(side=tk.TOP, fill=tk.BOTH, expand=tk.YES)
        
        columns = ('rank', 'id', 'name', 'class', 'received')
        displaycolumns = ('rank', 'name', 'class', 'received')
        self.treeview = ttk.Treeview(container, columns=columns, displaycolumns=displaycolumns, show='tree headings')
        self.treeview.heading('rank', text=language.get('rank'))
        self.treeview.heading('id', text=language.get('id'))
        self.treeview.heading('name', text=language.get('name'))
        self.treeview.heading('class', text=language.get('class'))
        self.treeview.heading('received', text=language.get('received'))
        self.treeview.column('#0', width=50, minwidth=50, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('rank', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('id', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('name', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('class', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.column('received', width=100, minwidth=100, anchor=tk.CENTER, stretch=tk.YES)
        self.treeview.pack(side=tk.LEFT, fill=tk.BOTH, expand=tk.YES)

        vertical_scrollbar = ttk.Scrollbar(container, orient=tk.VERTICAL)
        vertical_scrollbar.configure(command=self.treeview.yview)
        vertical_scrollbar.pack(side=tk.LEFT, fill=tk.Y)
        self.treeview.configure(yscrollcommand=vertical_scrollbar.set)


class CustomDirectory(filedialog.Directory):
    """Represents the final window for the user
    to choose a directory.
    """
    def __init__(self, master: tk.Misc, initialdir: str) -> None:
        """Initializes the custom directory.

        Args:
            master: Parent widget.
            initialdir: Initial directory.
        """
        super().__init__(master=master, initialdir=initialdir)


class Application(ttk.App):
    """Represents the graphical interface.

    Organizes all widgets and methods for 
    getting and setting information.
    """
    def __init__(self) -> None:
        """Initializes the application.
        """
        super().__init__()
        # icons.
        self.icon_size = (20, 20)
        self.wos_img = image_tk(WOS_IMG)
        self.memory_icon = image_tk(MEMORY_ICON, self.icon_size)
        self.class_icons: Dict[str, ImageTk.PhotoImage] = {}

        # settings.
        self.settings = Settings()
        self.language = Language(self.settings.language)

        self.title('WOS')
        self.geometry('650x650')
        self.iconphoto(True, self.wos_img)
        
        # style.
        self.theme = self.settings.theme
        self.font_size = self.settings.font_size
        self.font_weight = tk.NORMAL
        self.font_family = None
        self.font = (self.font_family, self.font_size, self.font_weight)
        
        # widgets.
        self.menubar = MenuBar(self, self.language)
        self.configure(menu=self.menubar)

        self.toolbar = ToolBar(self, self.language)
        self.toolbar.pack(side=tk.TOP, fill=tk.X)
        
        self.navbar = NavBar(self, self.language)
        self.navbar.pack(side=tk.TOP, fill=tk.X)

        self.pages_container = ttk.Frame(self)
        self.pages_container.pack(side=tk.TOP, fill=tk.BOTH, expand=tk.YES, padx=10, pady=10)
        self.pages_container.pack_propagate(False)

        self.home_page = HomePage(self.pages_container, self.language)
        self.meter_page = MeterPage(self.pages_container, self.language)
        self.chat_page = ChatPage(self.pages_container, self.language)
        self.location_page = LocationPage(self.pages_container, self.language)
        self.payload_page = PayloadPage(self.pages_container, self.language)

        self.memory_label = ttk.Label(self)
        self.memory_label.configure(image=self.memory_icon, compound=tk.LEFT)
        self.memory_label.configure(anchor=tk.E)
        self.memory_label.configure(text='Memory')
        self.memory_label.pack(side=tk.TOP, fill=tk.X)

        self.footer = Footer(self, self.language)
        self.footer.pack(side=tk.TOP, fill=tk.X)

        self.label = ttk.Label()
        self.label.configure(text='Scraping')

        self.button = ttk.Button()
        self.button.configure(text='Start')
        
        # initial state.
        self.apply_style()
        self.active_meter_page()
        
        # Disabling not used widgets.
        self.navbar.home_button.pack_forget()
        self.navbar.payload_button.pack_forget()

    def update_language(self) -> None:
        """Iterates through all widgets that have 
        pre-configured text and updates them.
        """
        self.menubar.entryconfigure(self.menubar.file_menu_index, label=self.language.get('file'))
        self.menubar.entryconfigure(self.menubar.help_menu_index, label=self.language.get('help'))
        self.menubar.help_menu.entryconfigure(self.menubar.about_menu_index, label=self.language.get('about'))

        self.toolbar.zoom_in_button.configure(text=self.language.get('zoom-in'))
        self.toolbar.zoom_out_button.configure(text=self.language.get('zoom-out'))
        self.toolbar.dark_theme_button.configure(text=self.language.get('dark'))
        self.toolbar.light_theme_button.configure(text=self.language.get('light'))
        self.toolbar.english_button.configure(text=self.language.get('english'))
        self.toolbar.portuguese_button.configure(text=self.language.get('portuguese'))
        self.toolbar.spanish_button.configure(text=self.language.get('spanish'))
        
        self.navbar.home_button.configure(text=self.language.get('home'))
        self.navbar.meter_button.configure(text=self.language.get('meter'))
        self.navbar.location_button.configure(text=self.language.get('location'))
        self.navbar.chat_button.configure(text=self.language.get('chat'))
        self.navbar.payload_button.configure(text=self.language.get('payload'))

        self.meter_page.notebook.tab(self.meter_page.damage_page, text=self.language.get('damage'))
        self.meter_page.notebook.tab(self.meter_page.healing_page, text=self.language.get('healing'))
        self.meter_page.notebook.tab(self.meter_page.received_page, text=self.language.get('received'))
        self.meter_page.reset_button.configure(text=self.language.get('reset'))
        self.meter_page.export_button.configure(text=self.language.get('export'))
        self.meter_page.edit_button.configure(text=self.language.get('edit player'))

        self.meter_page.damage_page.treeview.heading('id', text=self.language.get('id'))
        self.meter_page.damage_page.treeview.heading('name', text=self.language.get('name'))
        self.meter_page.damage_page.treeview.heading('class', text=self.language.get('class'))
        self.meter_page.damage_page.treeview.heading('damage', text=self.language.get('damage'))
        self.meter_page.damage_page.treeview.heading('rank', text=self.language.get('rank'))

        self.meter_page.healing_page.treeview.heading('id', text=self.language.get('id'))
        self.meter_page.healing_page.treeview.heading('name', text=self.language.get('name'))
        self.meter_page.healing_page.treeview.heading('class', text=self.language.get('class'))
        self.meter_page.healing_page.treeview.heading('healing', text=self.language.get('healing'))
        self.meter_page.healing_page.treeview.heading('rank', text=self.language.get('rank'))

        self.meter_page.received_page.treeview.heading('id', text=self.language.get('id'))
        self.meter_page.received_page.treeview.heading('name', text=self.language.get('name'))
        self.meter_page.received_page.treeview.heading('class', text=self.language.get('class'))
        self.meter_page.received_page.treeview.heading('received', text=self.language.get('received'))
        self.meter_page.received_page.treeview.heading('rank', text=self.language.get('rank'))

        self.chat_page.keyword_label.configure(text=self.language.get('keyword'))
        self.chat_page.search_button.configure(text=self.language.get('search'))
        self.chat_page.clear_button.configure(text=self.language.get('clear'))
        self.chat_page.treeview.heading('id', text=self.language.get('id'))
        self.chat_page.treeview.heading('name', text=self.language.get('name'))
        self.chat_page.treeview.heading('message', text=self.language.get('message'))
        self.chat_page.treeview.heading('time', text=self.language.get('time'))

        self.location_page.total_length_label.configure(text=self.language.get('total'))
        self.location_page.treeview.heading('id', text=self.language.get('id'))
        self.location_page.treeview.heading('name', text=self.language.get('name'))
        self.location_page.treeview.heading('class', text=self.language.get('class'))
        self.location_page.treeview.heading('buffs', text=self.language.get('buffs'))
        self.location_page.treeview.heading('minion', text=self.language.get('minion'))

        self.footer.copyright_label.configure(text=self.language.get('copyright'))

    def clear_pages_container(self) -> None:
        """Unpacks all widgets within the pages container.
        """
        for children in self.pages_container.winfo_children():
            children.pack_forget()

    def apply_style(self) -> None:
        """Applies the visual changes.
        """
        def direct_change(widget: tk.Misc) -> None:
            """Iterate through all child widgets recursively
            to apply settings that require direct changes.
            """
            if isinstance(widget, ttk.Entry) or isinstance(widget, ttk.Menu) or isinstance(widget, tk.Text):
                widget.configure(font=self.font)

            if isinstance(widget, ttk.Combobox):
                widget.configure(font=self.font)
                popdown = widget.tk.call('ttk::combobox::PopdownWindow', widget)
                widget.tk.call(f'{popdown}.f.l', 'configure', '-font', self.font)

            for children in widget.winfo_children():
                direct_change(children)

        style = ttk.Style()
        style.configure('Treeview', rowheight=self.font_size * 2)
        style.configure('.', font=self.font)
        style.theme_use(self.theme)
        direct_change(self)
        
        # toolbar.
        self.toolbar.dark_icon = image_tk(DARK_ICON, self.toolbar.icon_size)
        self.toolbar.light_icon = image_tk(LIGHT_ICON, self.toolbar.icon_size)
        self.toolbar.zoom_in_icon = image_tk(ZOOM_IN_ICON, self.toolbar.icon_size)
        self.toolbar.zoom_out_icon = image_tk(ZOOM_OUT_ICON, self.toolbar.icon_size)
        self.toolbar.portuguese_icon = image_tk(PORTUGUESE_ICON, self.toolbar.icon_size)
        self.toolbar.english_icon = image_tk(ENGLISH_ICON, self.toolbar.icon_size)
        self.toolbar.spanish_icon = image_tk(SPANISH_ICON, self.toolbar.icon_size)

        self.toolbar.dark_theme_button.configure(image=self.toolbar.dark_icon)
        self.toolbar.light_theme_button.configure(image=self.toolbar.light_icon)
        self.toolbar.zoom_in_button.configure(image=self.toolbar.zoom_in_icon)
        self.toolbar.zoom_out_button.configure(image=self.toolbar.zoom_out_icon)
        self.toolbar.portuguese_button.configure(image=self.toolbar.portuguese_icon)
        self.toolbar.english_button.configure(image=self.toolbar.english_icon)
        self.toolbar.spanish_button.configure(image=self.toolbar.spanish_icon)

        # nav bar.
        self.navbar.meter_icon = image_tk(METER_ICON, self.navbar.icon_size)
        self.navbar.location_icon = image_tk(LOCATION_ICON, self.navbar.icon_size)
        self.navbar.chat_icon = image_tk(CHAT_ICON, self.navbar.icon_size)

        self.navbar.meter_button.configure(image=self.navbar.meter_icon)
        self.navbar.location_button.configure(image=self.navbar.location_icon)
        self.navbar.chat_button.configure(image=self.navbar.chat_icon)

        # meter page.
        self.meter_page.damage_icon = image_tk(DAMAGE_ICON, self.meter_page.icon_size)
        self.meter_page.healing_icon = image_tk(HEALING_ICON, self.meter_page.icon_size)
        self.meter_page.received_icon = image_tk(RECEIVED_ICON, self.meter_page.icon_size)
        self.meter_page.reset_icon = image_tk(RESET_ICON, self.meter_page.icon_size)
        self.meter_page.export_icon = image_tk(EXPORT_ICON, self.meter_page.icon_size)
        self.meter_page.edit_icon = image_tk(EDIT_ICON, self.meter_page.icon_size)

        self.meter_page.notebook.tab(self.meter_page.damage_page, image=self.meter_page.damage_icon)
        self.meter_page.notebook.tab(self.meter_page.healing_page, image=self.meter_page.healing_icon)
        self.meter_page.notebook.tab(self.meter_page.received_page, image=self.meter_page.received_icon)
        self.meter_page.reset_button.configure(image=self.meter_page.reset_icon)
        self.meter_page.export_button.configure(image=self.meter_page.export_icon)
        self.meter_page.edit_button.configure(image=self.meter_page.edit_icon)

        # chat page.
        self.chat_page.search_icon = image_tk(SEARCH_ICON, self.chat_page.icon_size)
        self.chat_page.clear_icon = image_tk(CLEAR_ICON, self.chat_page.icon_size)

        self.chat_page.search_button.configure(image=self.chat_page.search_icon)
        self.chat_page.clear_button.configure(image=self.chat_page.clear_icon)

        # application
        self.memory_icon = image_tk(MEMORY_ICON, self.icon_size)
        self.memory_label.configure(image=self.memory_icon)

        self.class_icons['paladin'] = image_tk(PALADIN_ICON, self.icon_size)
        self.class_icons['priest'] = image_tk(PRIEST_ICON, self.icon_size)
        self.class_icons['mage'] = image_tk(MAGE_ICON, self.icon_size)
        self.class_icons['sekker'] = image_tk(SEKKER_ICON, self.icon_size)
        self.class_icons['templar'] = image_tk(TEMPLAR_ICON, self.icon_size)
        self.class_icons['barbarian'] = image_tk(BARBARIAN_ICON, self.icon_size)
        self.class_icons['rogue'] = image_tk(ROGUE_ICON, self.icon_size)
        self.class_icons['shaman'] = image_tk(SHAMAN_ICON, self.icon_size)
        self.class_icons['hunter'] = image_tk(HUNTER_ICON, self.icon_size)
        self.class_icons['chieftain'] = image_tk(CHIEFTAIN_ICON, self.icon_size)
        self.class_icons['blade dancer'] = image_tk(BLADE_DANCER_ICON, self.icon_size)
        self.class_icons['ranger'] = image_tk(RANGER_ICON, self.icon_size)
        self.class_icons['druid'] = image_tk(DRUID_ICON, self.icon_size)
        self.class_icons['warden'] = image_tk(WARDEN_ICON, self.icon_size)
        self.class_icons['beast master'] = image_tk(BEAST_MASTER_ICON, self.icon_size)
        self.class_icons['death knight'] = image_tk(DEATH_KNIGHT_ICON, self.icon_size)
        self.class_icons['necromancer']  = image_tk(NECROMANCER_ICON, self.icon_size)
        self.class_icons['warlock']  = image_tk(WARLOCK_ICON, self.icon_size)
        self.class_icons['charmer']  = image_tk(CHARMER_ICON, self.icon_size)
        self.class_icons['reaper']  = image_tk(REAPER_ICON, self.icon_size)
        self.class_icons[''] = image_tk(QUESTION_ICON, self.icon_size)

    def active_dark_mode(self) -> None:
        """Active the dark theme mode.
        """
        self.theme = self.settings.dark_theme
        self.apply_style()

    def active_light_mode(self) -> None:
        """Active the light theme mode.
        """
        self.theme = self.settings.light_theme
        self.apply_style()

    def active_home_page(self) -> None:
        """Active the home page.
        """
        self.clear_pages_container()
        self.home_page.pack(side=tk.TOP, fill=tk.BOTH, expand=tk.YES)

    def active_meter_page(self) -> None:
        """Active the meter page.
        """
        self.clear_pages_container()
        self.meter_page.pack(side=tk.TOP, fill=tk.BOTH, expand=tk.YES)

    def active_location_page(self) -> None:
        """Active the location page.
        """
        self.clear_pages_container()
        self.location_page.pack(side=tk.TOP, fill=tk.BOTH, expand=tk.YES)

    def active_chat_page(self) -> None:
        """Active the chat page.
        """
        self.clear_pages_container()
        self.chat_page.pack(side=tk.TOP, fill=tk.BOTH, expand=tk.YES)

    def active_payload_page(self) -> None:
        """Active the payload page.
        """
        self.clear_pages_container()
        self.payload_page.pack(side=tk.TOP, fill=tk.BOTH, expand=tk.YES)

    def zoom_in(self) -> None:
        """Applies an increase in font and icon size.
        """
        self.font_size += 2
        self.font = (self.font_family, self.font_size, self.font_weight)
        self.toolbar.icon_size = tuple(size + 2 for size in self.toolbar.icon_size)
        self.navbar.icon_size = tuple(size + 2 for size in self.navbar.icon_size)
        self.meter_page.icon_size = tuple(size + 2 for size in self.meter_page.icon_size)
        self.chat_page.icon_size = tuple(size + 2 for size in self.chat_page.icon_size)
        self.icon_size = tuple(size + 2 for size in self.icon_size)
        self.apply_style()

    def zoom_out(self) -> None:
        """Applies an reduction in font size to all text.
        """
        self.font_size -= 2
        self.font = (self.font_family, self.font_size, self.font_weight)
        self.toolbar.icon_size = tuple(size - 2 for size in self.toolbar.icon_size)
        self.navbar.icon_size = tuple(size -2 for size in self.navbar.icon_size)
        self.meter_page.icon_size = tuple(size - 2 for size in self.meter_page.icon_size)
        self.chat_page.icon_size = tuple(size - 2 for size in self.chat_page.icon_size)
        self.icon_size = tuple(size - 2 for size in self.icon_size)
        self.apply_style()

    def open_about_toplevel(self) -> AboutTopLevel:
        """Open the about top level.
        """
        about = AboutTopLevel(self, self.language)

        return about

    def open_export_toplevel(self) -> ExportTopLevel:
        """Open the export top level.
        """
        export = ExportTopLevel(self, self.language)
        self.apply_style()

        return export
    
    def open_edit_toplevel(self, id_: str, name: str, class_: str, classes: List[str]) -> EditTopLevel:
        """Open the edit top level.
        """
        edit = EditTopLevel(self, self.language, id_, name, class_, classes)
        self.apply_style()

        return edit

    def open_directory_dialog(self, initialdir: str) -> filedialog.Directory:
        """Open the directory dialog.
        """
        dialog = filedialog.Directory(master=self, initialdir=initialdir)
        self.apply_style()

        return dialog

    def clear_chat(self) -> None:
        """clear chat page.
        """
        treeview = self.chat_page.treeview
        treeview.delete(*treeview.get_children())

    def clear_location(self) -> None:
        """Clear location page.
        """
        treeview = self.location_page.treeview
        treeview.delete(*treeview.get_children())

    def clear_damage(self) -> None:
        """Clear damage page.
        """
        treeview = self.meter_page.damage_page.treeview
        treeview.delete(*treeview.get_children())

    def clear_healing(self) -> None:
        """Clear healing page.
        """
        treeview = self.meter_page.healing_page.treeview
        treeview.delete(*treeview.get_children())

    def clear_received(self) -> None:
        """Clear received page.
        """
        treeview = self.meter_page.received_page.treeview
        treeview.delete(*treeview.get_children())

    def insert_chat(self, id_: str, name: str, message: str, time: str) -> None:
        """Insert a new value in the chat page treeview.

        Args:
            id_: Id column.
            name: Name column.
            message: Message column.
            time: Time column.
        """
        treeview = self.chat_page.treeview
        treeview.insert('', tk.END, values=(id_, name, message, time))

    def insert_location(self, id_: str, name: str, class_: str, minion: str, buffs: List[str]) -> None:
        """Insert a new value in the location page treeview.

        Args:
            id_: Id column.
            name: Name column.
            class_: Class Column.
            minion: Minion name.
        """
        treeview = self.location_page.treeview
        icon = self.class_icons.get(class_, self.class_icons[''])
        player = treeview.insert('', tk.END, open=True, image=icon, values=(id_, name, self.language.get(class_), minion, len(buffs)))
        # player = treeview.insert('', tk.END, open=True, values=(id_, name, self.language.get(class_), minion, len(buffs)))
        # player = treeview.insert('', tk.END, open=True, values=(id_, name, self.language.get(class_), minion, ''))
        
        for buff in buffs:
            treeview.insert(player, tk.END, values=('', '', '', '', buff))

        treeview.insert('', tk.END)

    def insert_damage(self, rank: str, id_: str, name: str, class_: str, damage: str) -> None:
        """Insert a new value in the damage page treeview.

        Args:
            rank: Rank column.
            id_: Id column.
            name: Name column.
            class_: Class Column.
            damage: Damge column.
        """
        treeview = self.meter_page.damage_page.treeview
        icon = self.class_icons.get(class_, self.class_icons[''])
        treeview.insert('', tk.END, image=icon, values=(rank, id_, name, self.language.get(class_), damage))

    def insert_healing(self, rank: str, id_: str, name: str, class_: str, healing: str) -> None:
        """Insert a new value in the healing page treeview.

        Args:
            rank: Rank column.
            id_: Id column.
            name: Name column.
            class_: Class Column.
            healing: Healing column.
        """
        treeview = self.meter_page.healing_page.treeview
        icon = self.class_icons.get(class_, self.class_icons[''])
        treeview.insert('', tk.END, image=icon, values=(rank, id_, name, self.language.get(class_), healing))

    def insert_received(self, rank: str, id_: str, name: str, class_: str, received: str) -> None:
        """Insert a new value in the received page treeview.

        Args:
            rank: Rank column.
            id_: Id column.
            name: Name column.
            class_: Class Column.
            received: Received column.
        """
        treeview = self.meter_page.received_page.treeview
        icon = self.class_icons.get(class_, self.class_icons[''])
        treeview.insert('', tk.END, image=icon, values=(rank, id_, name, self.language.get(class_), received))

    def focus_chat_keyword_entry(self) -> None:
        """Focuses the keyword input widget on the chat page.
        """
        self.chat_page.keyword_entry.focus()

    def show_info_messagebox(self, title: str, message: str) -> None:
        """Open a window and display a message.

        Args:
            title: Window title.
            message: Window message.
        """
        messagebox.showinfo(title=title, message=message)

    def set_location_total(self, value: str) -> None:
        """Define the value of the widget  responsible 
        for displaying the total number of players.

        Args:
            value: Total number of players.
        """
        self.location_page.total_length_value_label.configure(text=value)

    def set_memory_text(self, value: str) -> None:
        """Define the value of the widget responsible 
        for displaying ram usage.

        Args:
            value: Total ram usage.
        """
        self.memory_label.configure(text=value)

    def set_chat_text(self, value: str) -> None:
        """Define the value of the text responsible
        for displaying the currently selected message 
        on the chat page.

        Args:
            value: Current selected message.
        """
        text = self.chat_page.text
        text.delete('1.0', tk.END)
        text.insert(tk.END, value)

    def get_treeview_data(self, treeview: ttk.Treeview) -> Dict:
        """Retrieves the values from a treeview.

        Args:
            treeview: Treeview that will be used.

        Returns:
            Data obtained.
        """
        data = {}

        for column in treeview['columns']:
            heading = treeview.heading(column, 'text')
            data[heading] = []

            for item in treeview.get_children():
                values = treeview.item(item, 'values')
                index = treeview['column'].index(column)
                data[heading].append(values[index])

        return data

    def get_damage(self) -> Dict:
        """Retrieves damage page data.

        Returns:
            Data obtained from damage page.
        """
        treeview = self.meter_page.damage_page.treeview

        return self.get_treeview_data(treeview)

    def get_healing(self) -> Dict:
        """Retrieves healing page data.

        Returns:
            Data obtained from healing page.
        """
        treeview = self.meter_page.healing_page.treeview

        return self.get_treeview_data(treeview)

    def get_received(self) -> Dict:
        """Retrieves received page data.

        Returns:
            Data obtained from received page.
        """
        treeview = self.meter_page.received_page.treeview

        return self.get_treeview_data(treeview)

    def get_chat_keyword(self) -> Optional[str]:
        """Retrieves the current value of 
        the keyword on the chat page.

        Returns:
            Current keyword value.
            Returns None if it does not have a keyword.
        """
        keyword = self.chat_page.keyword_entry.get().strip()

        return keyword if len(keyword) else None

    def get_chat_selection(self) -> Optional[Tuple]:
        """Retrieves the current selected row values
        on the chat page.

        Returns:
            Current selected row values.
            Returns None if not line is selected.
        """
        treeview = self.chat_page.treeview
        selection = treeview.selection()

        if not selection:
            return None

        for iid in selection:
            return treeview.item(iid, 'values')

    def get_damage_selection(self) -> Optional[Tuple]:
        """Returns the values of the selected row in the damage table.

        Returns:
            The selected row values, or None if no row is selected.
        """
        treeview = self.meter_page.damage_page.treeview
        selection = treeview.selection()

        if not selection:
            return None

        for iid in selection:
            return treeview.item(iid, 'values')

    def get_healing_selection(self) -> Optional[Tuple]:
        """Returns the values of the selected row in the healing table.

        Returns:
            The selected row values, or None if no row is selected.
        """
        treeview = self.meter_page.healing_page.treeview
        selection = treeview.selection()

        if not selection:
            return None

        for iid in selection:
            return treeview.item(iid, 'values')

    def get_received_selection(self) -> Optional[Tuple]:
        """Returns the values of the selected row in the received table.

        Returns:
            The selected row values, or None if no row is selected.
        """
        treeview = self.meter_page.received_page.treeview
        selection = treeview.selection()

        if not selection:
            return None

        for iid in selection:
            return treeview.item(iid, 'values')

    def get_meter_selection(self) -> Optional[Tuple]:
        """Returns the selected row from the active meter tab.

        Checks which meter page is currently displayed and retrieves the
        selection from its corresponding table.

        Returns:
            The selected row values, or None if no row is selected or the
            active tab is not a recognized meter page.
        """
        selected = self.meter_page.notebook.nametowidget(self.meter_page.notebook.select())

        if selected == self.meter_page.damage_page:
            return self.get_damage_selection()

        elif selected == self.meter_page.healing_page:
            return self.get_healing_selection()

        elif selected == self.meter_page.received_page:
            return self.get_received_selection()

        return None

