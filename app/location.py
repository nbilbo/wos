# default.
import json
import logging
import struct
import threading
import time
from pathlib import Path
from typing import Dict
from typing import List
from typing import Tuple

# local.
from app.settings import Settings


class Location:
    """Tracks the players in the current area.

    The roster is reset when an area is loaded (tag 7), players are added by
    location messages (tag 25) and removed when their entity leaves (tag 13).
    """
    AREA_TAG = 7
    REMOVE_TAG = 13
    TAG = 25
    PLAYER_ID_MIN = 0x00000100
    MAX_CLASS_ID = 20

    BUFF_TAG = 429
    BUFF_BODY = struct.Struct('<IIIiHH')
    BUFF_OPERATIONS = (0x00040000, 0x00040800)
    
    DATABASE_DIR = Path('database')
    CONSUMABLE_DIR = DATABASE_DIR / 'consumable_names'
    CONSUMABLE_CATEGORIES_FILE = Path('database') / Path('consumable_categories.json')

    def __init__(self) -> None:
        """Initializes an empty Location.
        """
        self.settings = Settings()
        
        # A dictionary used as an ordered set of player ids.
        self.players: Dict[int, None] = {}

        # player id -> slot -> (item id, expiry in epoch seconds or None)
        self.buffs: Dict[int, Dict] = {}

        self.consumable_names = self.load_consumable_names(self.settings.language)
        self.consumable_categories = self.load_consumable_categories_names()

        # The sniffer thread writes and the main thread reads.
        self.lock = threading.Lock()

    def load_consumable_names(self, language: str) -> Dict:
        filename = self.CONSUMABLE_DIR / f'{language}.json'

        if not filename.exists():
            return {}

        with filename.open('r', encoding='utf-8') as file:
            return json.load(file)

    def load_consumable_categories_names(self) -> Dict:
        if not self.CONSUMABLE_CATEGORIES_FILE.exists():
            return {}

        with self.CONSUMABLE_CATEGORIES_FILE.open('r', encoding='utf-8') as file:
            return json.load(file)

    def read_buff(self, body: bytes) -> bool:
        """Stores a consumable buff of a player."""
        if len(body) != self.BUFF_BODY.size:
            return False

        operation, target, influence, duration, _, item = self.BUFF_BODY.unpack(body)

        if operation not in self.BUFF_OPERATIONS or not item or not self.is_player(target):
            return False

        # A new potion, food or scroll replaces the one of the same category.
        slot = self.consumable_categories.get(str(item)) or influence
        expiry = None if duration < 0 else time.time() + duration / 1000

        with self.lock:
            self.buffs.setdefault(target, {})[slot] = (item, expiry)

        return True

    def describe_buffs(self, player_id: int) -> List[str]:
        """Returns the active buffs of a player as 'name (mm:ss), ...'."""
        now = time.time()

        with self.lock:
            buffs = list(self.buffs.get(player_id, {}).values())

        texts = []

        for item, expiry in buffs:
            if expiry is not None and expiry <= now:
                continue

            text = self.consumable_names.get(str(item), f'#{item}')

            if expiry is not None:
                minutes, seconds = divmod(int(expiry - now), 60)
                text = f'{text} ({minutes}:{seconds:02d})'

            texts.append(text)

        return texts

    def is_player(self, entity_id: int) -> bool:
        """Checks whether an entity ID matches the player ID format.

        Args:
            entity_id: Entity identifier to validate.

        Returns:
            True if the highest byte is zero and the ID is at least
            PLAYER_ID_MIN.
        """
        return (entity_id >> 24) == 0 and entity_id >= self.PLAYER_ID_MIN

    def get_players(self) -> Tuple[int, ...]:
        """Returns the IDs of the players in the area."""
        with self.lock:
            return tuple(self.players)

    def read(self, tag: int, body: bytes) -> bool:
        """Updates the roster from an area, location or removal message.

        Args:
            tag: Message identifier.
            body: Raw message body. Location: a 1 byte count followed by
                that many 32-bit little-endian IDs. Removal: one 32-bit ID.

        Returns:
            True if the message was processed, False otherwise.
        """
        if tag == self.AREA_TAG:
            with self.lock:
                self.players.clear()
                self.buffs.clear()

            return True

        if tag == self.REMOVE_TAG and len(body) == 4:
            entity_id = struct.unpack('<I', body)[0]

            with self.lock:
                self.players.pop(entity_id, None)
                self.buffs.pop(entity_id, None)

            return True

        if tag == self.BUFF_TAG:
            return self.read_buff(body)

        if tag != self.TAG or not body:
            return False

        count = body[0]

        if len(body) < 1 + count * 4:
            logging.error('Location body too short | count=%d | size=%d', count, len(body))
            return False

        ids = struct.unpack_from(f'<{count}I', body, 1)

        with self.lock:
            for entity_id in ids:
                if self.is_player(entity_id):
                    self.players[entity_id] = None

        return True
