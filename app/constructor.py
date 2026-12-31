# default.
import logging
import os
import queue
import threading
import tkinter as tk
from datetime import datetime
from tkinter import filedialog
from typing import Dict
from typing import List
from typing import Optional
from pprint import pprint

# third party.
import psutil
from pathlib import Path
from platformdirs import user_desktop_dir

# local.
from app.application import AboutTopLevel
from app.application import Application
from app.application import ChatPage
from app.application import DamagePage
from app.application import EditTopLevel
from app.application import ExportTopLevel
from app.application import HealingPage
from app.application import MenuBar
from app.application import MeterPage
from app.application import NavBar
from app.application import ReceivedPage
from app.application import ToolBar
from app.chat import Chat
from app.container import Container
from app.damage import Damage
from app.healing import Healing
from app.identity import Identity
from app.location import Location
from app.message import Message
from app.meter import Meter
from app.payload import Payload
from app.settings import Settings
from app.spawn import Spawn


class Constructor(object):
    """Coordinates the application components and their interactions.

    Connects the graphical interface to packet capture, message decoding,
    player statistics, chat processing, and periodic interface updates.
    """
    # Seconds without packets before a connection buffer is discarded.
    MESSAGE_TTL = 60.0

    # Seconds an incomplete message may wait for the rest of its bytes.
    # Longer than that means the stream is out of sync (garbage read as a size).
    STALL_TIMEOUT = 3.0

    # A container may hold other containers. Stop at this depth (garbage protection).
    MAX_CONTAINER_DEPTH = 3

    # Interface updates: how often the queue is read (ms) and how many
    # items are handled per turn, so the window never freezes.
    UI_INTERVAL_MS = 50
    UI_MAX_PER_TICK = 200

    def __init__(self) -> None:
        """Initializes the application controller and its components.

        Creates the application services, packet and message processors,
        shared state, and thread-safe queue used to update the interface.
        It also connects the interface controls to their corresponding handlers.

        """
        self.settings = Settings()
        self.application = Application()
        self.chat_messages = []
        self.chat_keyword = ''
        
        self.messages = {}
        self.messages_seen = {}
        self.synced = {}

        # The sniffer runs in another thread, and tkinter can only be used by
        # the main thread. The sniffer posts work here and the main thread reads it.
        self.ui_queue = queue.Queue()
        self.damage_dirty = threading.Event()
        self.healing_dirty = threading.Event()
        self.received_dirty = threading.Event()

        self.payload = Payload(callback=self.handle_payload)
        self.container = Container()
        self.identity = Identity()
        self.chat = Chat(self.identity)
        self.location = Location()
        self.damage = Damage()
        self.healing = Healing()
        self.spawn = Spawn()
        self.meter = Meter()
        
        self.bind_menubar(self.application.menubar)
        self.bind_toolbar(self.application.toolbar)
        self.bind_navbar(self.application.navbar)
        self.bind_meter_page(self.application.meter_page)
        self.bind_chat_page(self.application.chat_page)

    def bind_menubar(self, menubar: MenuBar) -> None:
        """Connects menu bar actions to their event handlers.

        Args:
            menubar: Menu bar whose menu entries will be configured.

        """
        menubar.help_menu.entryconfigure(menubar.about_menu_index, command=self.handle_application_about)

    def bind_toolbar(self, toolbar: ToolBar) -> None:
        """Connects toolbar buttons to their event handlers.

        Args:
            toolbar: Toolbar containing theme, zoom, and language controls.

        """
        dark_theme_button = toolbar.dark_theme_button
        dark_theme_button.configure(command=self.handle_application_dark_theme)

        light_theme_button = toolbar.light_theme_button
        light_theme_button.configure(command=self.handle_application_light_theme)

        zoom_in_button = toolbar.zoom_in_button
        zoom_in_button.configure(command=self.handle_application_zoom_in)

        zoom_out_button = toolbar.zoom_out_button
        zoom_out_button.configure(command=self.handle_application_zoom_out)

        portuguese_button = toolbar.portuguese_button
        portuguese_button.configure(command=self.handle_application_portuguese)

        english_button = toolbar.english_button
        english_button.configure(command=self.handle_application_english)

        spanish_button = toolbar.spanish_button
        spanish_button.configure(command=self.handle_application_spanish)

    def bind_navbar(self, navbar: NavBar) -> None:
        """Connects navigation buttons to page-switching handlers.

        Args:
            navbar: Navigation bar containing the application page buttons.

        """
        home_button = navbar.home_button
        home_button.configure(command=self.handle_application_home_page)

        meter_button = navbar.meter_button
        meter_button.configure(command=self.handle_application_meter_page)

        location_button = navbar.location_button
        location_button.configure(command=self.handle_application_location_page)

        chat_button = navbar.chat_button
        chat_button.configure(command=self.handle_application_chat_page)

        payload_button = navbar.payload_button
        payload_button.configure(command=self.handle_application_payload_page)

    def bind_meter_page(self, page: MeterPage) -> None:
        """Connects the meter page controls to their handlers.

        Args:
            page: Meter page containing reset and export buttons.

        """
        reset_button = page.reset_button
        reset_button.configure(command=self.handle_application_reset_meter)

        export_button = page.export_button
        export_button.configure(command=self.handle_application_open_export)

        edit_button = page.edit_button
        edit_button.configure(command=self.handle_application_open_edit)

        damage_treeview = page.damage_page.treeview
        damage_treeview.bind('<Double-1>', lambda _event: self.handle_application_open_edit())

        healing_treeview = page.healing_page.treeview
        healing_treeview.bind('<Double-1>', lambda _event: self.handle_application_open_edit())

        received_treeview = page.received_page.treeview
        received_treeview.bind('<Double-1>', lambda _event: self.handle_application_open_edit())

    def bind_chat_page(self, page: ChatPage) -> None:
        """Connects the chat page controls and selection events.

        Args:
            page: Chat page containing the search, results, and clear controls.

        """
        search_button = page.search_button
        search_button.configure(command=self.handle_application_chat_search)

        keyword_entry = page.keyword_entry
        keyword_entry.bind('<Return>', lambda _event: self.handle_application_chat_search())

        treeview = page.treeview
        treeview.bind('<<TreeviewSelect>>', lambda _event: self.handle_application_chat_selection())

        clear_button = page.clear_button
        clear_button.configure(command=self.handle_application_chat_clear)
        
    def bind_about_toplevel(self, about: AboutTopLevel) -> None:
        """Connects the close button of the About window.

        Args:
            about: About window whose close button will be configured.

        """
        close_button = about.close_button
        close_button.configure(command=lambda: about.destroy())

    def bind_export_toplevel(self, export: ExportTopLevel) -> None:
        """Connects the directory and confirmation controls of the export window.

        Args:
            export: Export window whose controls will be configured.

        """
        directory_button = export.directory_button
        directory_button.configure(command=lambda: self.handle_application_ask_directory_export(export))

        confirm_button = export.confirm_button
        confirm_button.configure(command=lambda: self.handle_application_confirm_export(export))

    def bind_edit_toplevel(self, edit: EditTopLevel) -> None:
        """Connects the edit window's save button to its confirmation handler.

        Args:
            edit: Edit window whose save button will be configured.
        """
        save_button = edit.save_button
        save_button.configure(command=lambda: self.handle_application_confirm_edit(edit))

    def handle_application_portuguese(self) -> None:
        """Switches the application interface to Brazilian Portuguese.
        """
        self.location.consumable_names = self.location.load_consumable_names('pt_BR')
        self.location.mob_types = self.location.load_mob_types('pt_BR')
        self.application.language.set_language('pt_BR')
        self.application.update_language()

    def handle_application_english(self) -> None:
        """Switches the application interface to English.
        """
        self.location.consumable_names = self.location.load_consumable_names('en_US')
        self.location.mob_types = self.location.load_mob_types('en_US')
        self.application.language.set_language('en_US')
        self.application.update_language()

    def handle_application_spanish(self) -> None:
        """Switches the application interface to Spanish.
        """
        self.location.consumable_names = self.location.load_consumable_names('es_ES')
        self.location.mob_types = self.location.load_mob_types('es_ES')
        self.application.language.set_language('es_ES')
        self.application.update_language()

    def handle_application_about(self) -> None:
        """Opens the About window and connects its controls.
        """
        about = self.application.open_about_toplevel()
        self.bind_about_toplevel(about)

    def handle_application_dark_theme(self) -> None:
        """Activates the application's dark theme.
        """
        self.application.active_dark_mode()

    def handle_application_light_theme(self) -> None:
        """Activates the application's light theme.
        """
        self.application.active_light_mode()

    def handle_application_zoom_in(self) -> None:
        """Increases the application interface zoom level.
        """
        self.application.zoom_in()

    def handle_application_zoom_out(self) -> None:
        """Decreases the application interface zoom level.
        """
        self.application.zoom_out()

    def handle_application_home_page(self) -> None:
        """Displays the application's home page.
        """
        self.application.active_home_page()

    def handle_application_meter_page(self) -> None:
        """Displays the meter page.
        """
        self.application.active_meter_page()

    def handle_application_location_page(self) -> None:
        """Displays the player location page.
        """
        self.application.active_location_page()

    def handle_application_chat_page(self) -> None:
        """Displays the chat page.
        """
        self.application.active_chat_page()

    def handle_application_payload_page(self) -> None:
        """Displays the captured payload page.
        """
        self.application.active_payload_page()

    def handle_application_reset_meter(self) -> None:
        """Clears the damage, healing, and received statistics.

        Resets the dirty flags, meter ownership totals, and corresponding
        tables displayed by the application.
        """
        self.damage_dirty.clear()
        self.healing_dirty.clear()
        self.received_dirty.clear()

        self.meter.clear_damage_owners()
        self.meter.clear_healing_owners()
        self.meter.clear_received_owners()

        self.application.clear_damage()
        self.application.clear_healing()
        self.application.clear_received()

    def handle_application_chat_search(self) -> None:
        """Filters the stored chat messages using the entered keyword.

        Updates the displayed results and clears the currently selected
        message text before inserting the matching messages.
        """
        keyword = self.application.get_chat_keyword() or ''
        self.chat_keyword = keyword.lower()
        chat = self.get_chat_messages(keyword)
        self.application.clear_chat() 
        self.application.set_chat_text('')

        for value in chat:
            player_id, player_name, player_text, formatted_time = value
            self.application.insert_chat(player_id, player_name, player_text, formatted_time)

    def handle_application_chat_selection(self) -> None:
        """Displays the text of the currently selected chat message.
        """
        selection = self.application.get_chat_selection()
        if selection is not None:
            id_, name, text, time = selection
            self.application.set_chat_text(text)

    def handle_application_chat_clear(self) -> None:
        """Clears the stored chat messages and the chat page contents.
        """
        self.chat_messages.clear()
        self.application.clear_chat()
        self.application.set_chat_text('')

    def handle_application_open_edit(self) -> None:
        """Opens the edit window.
        """
        selection = self.application.get_meter_selection()

        if selection is None:
            return

        id_ = selection[1]
        name = selection[2]
        class_ = selection[3]
        classes = [self.application.language.get(class_ ) for class_ in self.identity.classes.values()]

        edit = self.application.open_edit_toplevel(id_, name, class_, classes)
        self.bind_edit_toplevel(edit)
        edit.grab_set()

    def handle_application_open_export(self) -> None:
        """Opens the export window and sets the desktop as its initial directory.
        """
        desktop = user_desktop_dir()
        export = self.application.open_export_toplevel()
        export.directory_entry.insert(tk.END, desktop)
        self.bind_export_toplevel(export)

    def handle_application_ask_directory_export(self, export: ExportTopLevel) -> None:
        """Opens a directory chooser for the export destination.

        Args:
            export: Export window containing the directory entry to update.
        """
        initialdir = export.directory_entry.get()
        dialog = self.application.open_directory_dialog(initialdir)

        directory = dialog.show()
        directory = directory if len(directory) else initialdir

        export.directory_entry.delete(0, tk.END)
        export.directory_entry.insert(tk.END, str(directory))

    def handle_application_confirm_export(self, export: ExportTopLevel) -> None:
        """Exports the damage, healing, and received tables as text files.

        Args:
            export: Export window containing the selected destination directory.
        """
        directory = Path(export.directory_entry.get())

        damage = self.application.get_damage()
        healing = self.application.get_healing()
        received = self.application.get_received()

        damage_file_name = directory / self.application.language.get('damage.txt')
        healing_file_name = directory / self.application.language.get('healing.txt')
        received_file_name = directory / self.application.language.get('received.txt')

        damage_file_title = self.application.language.get('wos - damage')
        healing_file_title = self.application.language.get('wos - healing')
        received_file_title = self.application.language.get('wos - received')

        self.export_table_txt(damage_file_name, damage_file_title, damage)
        self.export_table_txt(healing_file_name, healing_file_title, healing)
        self.export_table_txt(received_file_name, received_file_title, received)

        export.destroy()
        self.application.show_info_messagebox(self.application.language.get('info'), self.application.language.get('success'))

    def handle_application_confirm_edit(self, edit: EditTopLevel) -> None:
        """Validates and saves the player information entered in the edit window.

        Checks the player ID, name, and class before updating the identity
        records. Displays an error message if any value is invalid; otherwise,
        closes the edit window and displays a success message.

        Args:
            edit: Edit window containing the player information to save.
        """
        player_id = edit.id_entry.get().strip()
        player_name = edit.name_entry.get().strip()
        player_class = edit.class_variable.get().strip()
        player_class_id = self.get_class_id(player_class)

        if not len(player_id) or not player_id.isnumeric():
            title = self.application.language.get('error')
            message = self.application.language.get('invalid player id')
            self.application.show_info_messagebox(title, message)
            return

        if not len(player_name):
            title = self.application.language.get('error')
            message = self.application.language.get('invalid player name')
            self.application.show_info_messagebox(title, message)
            return

        if not len(player_class):
            title = self.application.language.get('error')
            message = self.application.language.get('invalid player class')
            self.application.show_info_messagebox(title, message)
            return

        if not player_class_id:
            title = self.application.language.get('error')
            message = self.application.language.get('invalid class id')
            self.application.show_info_messagebox(title, message)
            return

        self.identity.register_player(int(player_id), player_name)
        self.identity.register_player_class(int(player_id), player_class_id)

        edit.destroy()
        title = self.application.language.get('success')
        message = self.application.language.get('success') 
        self.application.show_info_messagebox(title, message)

    def export_table_txt(self, filename: str, title: str, data: Dict) -> None:
        """Writes table data to a formatted text file.

        Column names are used as headers, and values are aligned according
        to each column's width.

        Args:
            filename: Destination path of the text file.
            title: Title displayed at the top of the exported file.
            data: Mapping of column names to their respective column values.
        """
        columns = list(data.keys())
        rows = list(zip(*data.values()))

        widths = []

        for column in columns:
            values = [str(value) for value in data[column]]
            width = max([len(column)] + [len(value) for value in values])
            widths.append(width)

        header = '   '.join(
            column.upper().ljust(width)
            for column, width in zip(columns, widths)
        )

        separator = '   '.join(
            '-' * width
            for width in widths
        )

        with open(filename, 'w', encoding='utf-8') as file:
            file.write('=' * len(header) + '\n')
            file.write(title.center(len(header)) + '\n')
            file.write('=' * len(header) + '\n\n')

            file.write(header + '\n')
            file.write(separator + '\n')

            for row in rows:
                formatted_row = '   '.join(
                    str(value).rjust(width)
                    if column in ('rank', 'id', 'damage', 'healing', 'received')
                    else str(value).ljust(width)
                    for column, value, width in zip(columns, row, widths)
                )

                file.write(formatted_row + '\n')

            file.write('\n')
            file.write('=' * len(header) + '\n')

    def drop_idle_buffers(self, now: float) -> None:
        """Discards message buffers that have not received data within the TTL.

        Removes the buffer, last-seen timestamp, and synchronization state
        associated with each inactive client port.

        Args:
            now: Current packet capture timestamp, in seconds.
        """
        idle = [port for port, seen in self.messages_seen.items() if now - seen > self.MESSAGE_TTL]

        for port in idle:
            self.messages.pop(port, None)
            self.messages_seen.pop(port, None)
            self.synced.pop(port, None)

    def handle_payload(self, value: Dict) -> None:
        """Processes a reconstructed TCP payload and extracts complete messages.

        Maintains a separate message buffer and synchronization state for
        each destination port. Resets the stream when packet loss or a stalled
        incomplete message makes its framing unreliable.

        Args:
            value: Dictionary containing the reconstructed payload and its
                capture metadata.
        """
        port = value['payload_destiny_port']
        payload_time = float(value['payload_time'])
        received_at = datetime.fromtimestamp(payload_time)

        self.drop_idle_buffers(payload_time)

        # Reuse the buffer of this connection, so messages split
        # across packets can be completed.
        message = self.messages.get(port)

        if message is None:
            message = self.messages[port] = Message()
            self.synced[port] = False

        self.messages_seen[port] = payload_time

        # Bytes were lost on the network: the framing of the stream is unknown now.
        if value.get('payload_gap'):
            message.reset()
            self.synced[port] = False

        # An incomplete message waiting for too long: a wrong size was read.
        if self.synced[port] and message.is_stalled(self.STALL_TIMEOUT):
            logging.error('Message stream stalled for more than %.0f s, resynchronising', self.STALL_TIMEOUT)
            message.reset()
            self.synced[port] = False

        # There is no marker inside the stream to find where a message begins.
        # A segment that follows the end of a "send" (PSH) is the safest place to start.
        if not self.synced[port]:
            if not value.get('payload_boundary'):
                return

            self.synced[port] = True

        messages = message.feed(value['payload'])

        if message.broken:
            message.broken = False
            self.synced[port] = False

        for tag, body in messages:
            self.dispatch_message(tag, body, received_at)

    def dispatch_message(self, tag: int, body: bytes, received_at: datetime, depth: int = 0) -> None:
        """Dispatches a decoded message to the appropriate handler.

        Container messages are decompressed and recursively dispatched.
        Errors in an individual handler are logged without preventing the
        remaining handlers from processing the message.

        Args:
            tag: Message identifier.
            body: Raw message body.
            received_at: Timestamp associated with the captured message.
            depth: Current nested-container depth. Defaults to 0.
        """
        if tag == Container.TAG:
            if depth >= self.MAX_CONTAINER_DEPTH:
                logging.error('Container inside container too deep, ignored | size=%d', len(body))
                return

            try:
                inner_messages = self.container.read(body)

            except Exception:
                logging.exception('Erro ao abrir o container | size=%d | body=%s', len(body), body[:64].hex())
                return

            for inner_tag, inner_body in inner_messages:
                self.dispatch_message(inner_tag, inner_body, received_at, depth + 1)

            return

        handlers = (
            ('location', lambda: self.handle_location(tag, body)),
            ('chat', lambda: self.handle_chat(tag, body, received_at)),
            ('identity', lambda: self.handle_identity(tag, body)),

            ('damage', lambda: self.handle_damage(tag, body)),
            ('healing', lambda: self.handle_healing(tag, body)),
            ('received', lambda: self.handle_received(tag, body)),
            ('spawn', lambda: self.handle_spawn(tag, body)),
        )

        for name, handler in handlers:
            try:
                handler()

            except Exception:
                logging.exception(
                    'Erro no handler %s | tag=%d | size=%d | body=%s',
                    name,
                    tag,
                    len(body),
                    body[:64].hex()
                )

    def handle_identity(self, tag: int, body: bytes) -> None:
        """Processes an identity message and updates player information.

        Args:
            tag: Message identifier.
            body: Raw message body.
        """
        self.identity.read(tag, body)

    def handle_damage(self, tag: int, body: bytes) -> None:
        """Processes a damage message and updates the damage meter.

        Marks the damage table as needing a refresh when valid damage data
        has been registered.

        Args:
            tag: Message identifier.
            body: Raw message body.
        """
        damage = self.damage.read(tag, body)

        if damage is not None:
            self.meter.register_damage(damage)
            self.damage_dirty.set()

    def handle_healing(self, tag: int, body: bytes) -> None:
        """Processes a healing message and updates the healing meter.

        Marks the healing table as needing a refresh when valid healing data
        has been registered.

        Args:
            tag: Message identifier.
            body: Raw message body.
        """
        healing = self.healing.read(tag, body)

        if healing is not None:
            self.meter.register_healing(healing)
            self.healing_dirty.set()

    def handle_received(self, tag: int, body: bytes) -> None:
        """Processes a received-damage message and updates the received meter.

        Marks the received-damage table as needing a refresh when valid data
        has been registered.

        Args:
            tag: Message identifier.
            body: Raw message body.
        """
        received = self.damage.read(tag, body)

        if received is not None:
            self.meter.register_received(received)
            self.received_dirty.set()

    def handle_spawn(self, tag: int, body: bytes) -> None:
        """Processes a spawn message and registers entity ownership.

        Args:
            tag: Message identifier.
            body: Raw message body.
        """
        spawn = self.spawn.read(tag, body)

        if spawn is not None:
            self.meter.register_spawn(spawn)
            self.location.register_spawn(spawn)

    def handle_location(self, tag: int, body: bytes) -> None:
        """Processes a location message and updates the player roster.

        Args:
            tag: Message identifier.
            body: Raw message body.
        """
        self.location.read(tag, body)

    def handle_chat(self, tag: int, body: bytes, received_at: datetime) -> None:
        """Processes a chat message and stores it for searching and display.

        Registers the sender's identity, formats the message timestamp, and
        queues a user-interface update when the message matches the active filter.

        Args:
            tag: Message identifier.
            body: Raw message body.
            received_at: Timestamp associated with the captured message.
        """
        chat = self.chat.read(tag, body)
        
        if chat is not None:
            player_id, player_name, player_text = chat
            self.identity.register_player(player_id, player_name)
            formatted_time = received_at.strftime(self.settings.formatted_time)

            message = (player_id, player_name, player_text, formatted_time)
            self.chat_messages.append(message)

            if not self.chat_keyword or any(self.chat_keyword in str(value).lower() for value in message):
                self.post_ui(self.application.insert_chat, player_id, player_name, player_text, formatted_time)

    def refresh_application_damage(self) -> None:
        """Refreshes the damage table using the current player totals.
        """
        players = self.meter.get_players_damage()
        self.application.clear_damage()

        for index, (player_id, player_damage) in enumerate(players, start=1):
            player_name = self.identity.players_name.get(str(player_id), str(player_id))
            player_class = self.identity.players_class.get(str(player_id), -1)
            player_class_name = self.identity.classes.get(str(player_class))
            self.application.insert_damage(str(index), str(player_id), player_name, player_class_name, f'{player_damage:,}'.replace(',', ' '))

    def refresh_application_healing(self) -> None:
        """Refreshes the healing table using the current player totals.
        """
        players = self.meter.get_players_healing()
        self.application.clear_healing()

        for index, (player_id, player_healing) in enumerate(players, start=1):
            player_name = self.identity.players_name.get(str(player_id), str(player_id))
            player_class = self.identity.players_class.get(str(player_id), -1)
            player_class_name = self.identity.classes[str(player_class)]
            self.application.insert_healing(str(index), str(player_id), player_name, player_class_name, f'{player_healing:,}'.replace(',', ' '))

    def refresh_application_received(self) -> None:
        """Refreshes the received-damage table using the current player totals.
        """
        players = self.meter.get_players_received()
        self.application.clear_received()

        for index, (player_id, player_received) in enumerate(players, start=1):
            player_name = self.identity.players_name.get(str(player_id), str(player_id))
            player_class = self.identity.players_class.get(str(player_id), -1)
            player_class_name = self.identity.classes.get(str(player_class))
            self.application.insert_received(str(index), str(player_id), player_name, player_class_name,  f'{player_received:,}'.replace(',', ' '))

    def refresh_application_location(self) -> None:
        """Refreshes the player roster and schedules the next update.
        """
        players = self.location.get_players()

        self.application.clear_location()
        self.application.set_location_total(str(len(players))) 
        sorted_players = []

        for player_id in players:
            player_name = self.identity.players_name.get(str(player_id), str(player_id))
            player_class = self.identity.players_class.get(str(player_id), -1)
            player_class_name = self.identity.classes.get(str(player_class))
            sorted_players.append((player_id, player_name, player_class_name))

        # sorted_players = sorted(sorted_players, key=lambda value: value[1])
        # sorted_players = sorted(sorted_players, key=lambda value: self.application.language.get(value[2]))
        sorted_players = sorted(sorted_players, key=lambda value: (self.application.language.get(value[2]), value[1]))

        for player in sorted_players:
            player_id, player_name, player_class_name = player
            minion = self.location.describe_mob_type(player_id)
            buffs = self.location.describe_buffs(player_id)
            self.application.insert_location(player_id, player_name, player_class_name, minion, buffs)
            
        self.application.after(1000, self.refresh_application_location)

    def refresh_application_memory(self) -> None:
        """Updates the displayed memory usage and schedules the next measurement.

        The resident set size (RSS) of the current process is displayed in MB.
        """
        process = psutil.Process(os.getpid())
        memory = process.memory_info().rss
        self.application.set_memory_text(f'{memory / (1024 ** 2):.2f} MB')
        self.application.after(1000, self.refresh_application_memory)
            
    def post_ui(self, function, *args) -> None:
        """Schedules a function to run in the Tkinter main thread.

        This method can be called from worker threads. It places the function
        and its arguments in the queue; the main thread executes them later.

        Args:
            function: Callable to execute in the main thread.
            *args: Positional arguments passed to the callable.
        """
        self.ui_queue.put((function, args))

    def process_ui_queue(self) -> None:
        """Processes pending interface updates in the Tkinter main thread.

        Handles a limited number of queued callbacks per cycle, refreshes
        meter tables marked as outdated, and schedules the next queue check.
        """
        try:
            for _ in range(self.UI_MAX_PER_TICK):
                try:
                    function, args = self.ui_queue.get_nowait()

                except queue.Empty:
                    break

                try:
                    function(*args)

                except Exception:
                    logging.exception('Error updating the interface | %s', getattr(function, '__name__', function))

            # Clear the flag before reading, so a damage that arrives
            # during the redraw marks the table as outdated again.
            if self.damage_dirty.is_set():
                self.damage_dirty.clear()
                self.refresh_application_damage()

            if self.healing_dirty.is_set():
                self.healing_dirty.clear()
                self.refresh_application_healing()

            if self.received_dirty.is_set():
                self.received_dirty.clear()
                self.refresh_application_received()

        except Exception:
            logging.exception('Error processing the interface queue')

        finally:
            self.application.after(self.UI_INTERVAL_MS, self.process_ui_queue)

    def get_chat_messages(self, keyword: str) -> List:
        """Returns stored chat messages containing the specified keyword.

        The keyword is matched case-insensitively against every value in
        each stored chat message.

        Args:
            keyword: Text used to filter the stored chat messages.

        Returns:
            A list containing the matching chat message records.
        """
        data = []

        for message in self.chat_messages:
            if any([keyword.lower() in str(value).lower().strip() for value in message]):
                data.append(message)

        return data

    def get_class_id(self, class_name: str) -> Optional[int]:
        """Finds the numeric class ID matching a translated class name.

        The comparison is case-insensitive and uses the active interface
        language to translate the stored class definitions.

        Args:
            class_name: Translated class name selected in the edit window.

        Returns:
            The numeric class ID if a matching class is found, otherwise None.
        """
        for key, value in self.identity.classes.items():
            if self.application.language.get(value).lower() == class_name.lower():
                return int(key)

        return None

    def start(self) -> None:
        """Starts packet capture and the application's main event loop.

        Starts the periodic location, memory, and interface-queue updates
        before entering Tkinter's main loop.
        """
        self.payload.start_sniffing()
        self.refresh_application_location()
        self.refresh_application_memory()
        self.process_ui_queue()
        self.application.mainloop()

