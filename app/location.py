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
    location messages (tag 25) and removed when their entity leaves (tag 13)
    or dies (tag 14).

    Consumable buffs and minion ownership are also tracked for each player.
    """

    AREA_TAG = 7
    REMOVE_TAG = 13
    TAG = 25
    PLAYER_ID_MIN = 0x00000100
    # Death: u16 corpse number, u32 entity id, u32 zero, 2 more bytes.
    DEATH_TAG = 14
    DEATH_BODY_SIZE = 12
    MAX_CLASS_ID = 20

    BUFF_TAG = 429
    BUFF_BODY = struct.Struct('<IIIiHH')
    BUFF_OPERATIONS = (0x00040000, 0x00040800)

    DATABASE_DIR = Path('database')
    CONSUMABLE_DIR = DATABASE_DIR / 'consumable_names'
    MOB_TYPES_DIR = DATABASE_DIR / 'mob_types'
    VOID_MOB_TYPES = MOB_TYPES_DIR / 'void.json'
    CONSUMABLE_CATEGORIES_FILE = Path('database') / 'consumable_categories.json'

    def __init__(self) -> None:
        """Initialize the location tracker and its data collections.

        Loads consumable names, consumable categories and minion type names
        using the language configured in the application.
        """
        self.settings = Settings()

        # A dictionary used as an ordered set of player ids.
        self.players: Dict[int, None] = {}
        self.spawn_owners: Dict[int, Tuple[int, int]] = {}

        # player id -> slot -> (item id, expiry in epoch seconds or None)
        self.buffs: Dict[int, Dict] = {}

        self.consumable_names = self.load_consumable_names(self.settings.language)
        self.consumable_categories = self.load_consumable_categories_names()
        self.mob_types = self.load_mob_types(self.settings.language)
        self.void_mob_types = self.load_void_mob_types()

        # The sniffer thread writes and the main thread reads.
        self.lock = threading.Lock()

    def load_consumable_names(self, language: str) -> Dict:
        """Load consumable names for the selected language.

        Args:
            language: Language code used to select the consumable names file.

        Returns:
            A dictionary mapping consumable IDs to their translated names.
            Returns an empty dictionary if the file does not exist.
        """
        filename = self.CONSUMABLE_DIR / f'{language}.json'

        if not filename.exists():
            return {}

        with filename.open('r', encoding='utf-8') as file:
            return json.load(file)

    def load_consumable_categories_names(self) -> Dict:
        """Load the categories associated with consumable items.

        Returns:
            A dictionary mapping consumable IDs to their category identifiers.
            Returns an empty dictionary if the database file does not exist.
        """
        if not self.CONSUMABLE_CATEGORIES_FILE.exists():
            return {}

        with self.CONSUMABLE_CATEGORIES_FILE.open('r', encoding='utf-8') as file:
            return json.load(file)

    def load_mob_types(self, language: str) -> Dict:
        """Load minion type information for the selected language.

        Args:
            language: Language code used to select the minion types file.

        Returns:
            A dictionary containing minion type IDs and their translated
            information. Returns an empty dictionary if the file does not exist.
        """
        filename = self.MOB_TYPES_DIR / f'{language}.json'

        if not filename.exists():
            return {}

        with filename.open('r', encoding='utf-8') as file:
            return json.load(file)

    def load_void_mob_types(self) -> List:
        """Load minion types that should be ignored.

        Returns:
            A list containing the excluded minion type IDs. 
            Returns an empty list if the file is absent.
        """
        if not self.VOID_MOB_TYPES.exists():
            return []

        with self.VOID_MOB_TYPES.open('r', encoding='utf-8') as file:
            return json.load(file)

    def register_spawn(self, spawn: Tuple[int, int, int]) -> None:
        """Register a minion and associate it with its owner.

        Args:
            spawn: Tuple containing the minion type ID, entity ID and owner ID.
                The spawn is ignored if the owner is not a valid player or
                the minion type is included in the exclusion list.
        """
        type_id, entity_id, owner_id = spawn

        if not self.is_player(owner_id) or str(type_id) in self.void_mob_types:
            return

        with self.lock:
            self.spawn_owners[owner_id] = (type_id, entity_id)

    def read_buff(self, body: bytes) -> bool:
        """Read and register a consumable buff message.

        Validates the message structure, operation, target player and item ID.
        A new buff replaces an existing buff belonging to the same category.

        Args:
            body: Raw message body containing the buff information.

        Returns:
            True if the buff was successfully registered, False otherwise.
        """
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
        """Return the active consumable buffs of a player.

        Expired buffs are omitted. Timed buffs include their remaining duration
        in minutes and seconds.

        Args:
            player_id: ID of the player whose buffs should be retrieved.

        Returns:
            A list of formatted buff names and remaining durations.
        """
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
                # text = f'{item} {text} ({minutes}:{seconds:02d})'
                # text = f'({minutes}:{seconds:02d}) {text} {item} '
                text = f'({minutes}:{seconds:02d}) {text}'

            texts.append(text)

        return texts

    def describe_mob_type(self, player_id: int) -> str:
        """Return the minion type associated with a player.

        Args:
            player_id: ID of the player who owns the minion.

        Returns:
            The minion type ID and translated name, or an empty string if
            the player has no registered minion.
        """
        with self.lock:
            type_id, _ = self.spawn_owners.get(player_id, (None, None))

        if type_id is None:
            return ''

        name = self.mob_types.get(str(type_id), {}).get('name', str(type_id))

        return f'{name}'

    def is_player(self, entity_id: int) -> bool:
        """Check whether an entity ID matches the player ID format.

        Args:
            entity_id: Entity identifier to validate.

        Returns:
            True if the highest byte is zero and the ID is at least
            PLAYER_ID_MIN, False otherwise.
        """
        return (entity_id >> 24) == 0 and entity_id >= self.PLAYER_ID_MIN

    def get_players(self) -> Tuple[int, ...]:
        """Return the IDs of the players currently in the area.

        Returns:
            A tuple containing the registered player IDs.
        """
        with self.lock:
            return tuple(self.players)

    def remove_entity(self, entity_id: int) -> None:
        """Remove a player or minion that left the area or died.

        Args:
            entity_id: ID of the removed entity. A player loses the buffs and
                the minion; a minion is detached from its owner.
        """
        with self.lock:
            self.players.pop(entity_id, None)
            self.buffs.pop(entity_id, None)

            for owner_id, (_, minion_id) in list(self.spawn_owners.items()):
                if entity_id in (owner_id, minion_id):
                    del self.spawn_owners[owner_id]

    def read_count(self, body: bytes) -> Tuple[int, int]:
        """Read the player count, a variable length integer.

        Each byte holds 7 bits, least significant first; the high bit means
        that another byte follows (137 is sent as 89 01).

        Args:
            body: Raw location message body.

        Returns:
            The count and the number of bytes it takes.
        """
        count = 0

        for index, byte in enumerate(body[:5]):
            count |= (byte & 0x7F) << (7 * index)

            if not byte & 0x80:
                return count, index + 1

        return 0, 0

    def read(self, tag: int, body: bytes) -> bool:
        """Process an area, location, removal, death or buff message.

        Area messages clear the current roster and associated data. Location
        messages register valid players, removal messages delete an entity
        and its associated information, and buff messages update consumable
        effects.

        Args:
            tag: Message identifier.
            body: Raw message body. Location messages contain a variable
                length player count followed by 32-bit little-endian entity IDs.
                Removal messages contain one 32-bit entity ID. Buff messages
                contain the structure defined by BUFF_BODY.

        Returns:
            True if the message was processed successfully, False if the
            message is invalid or has an unsupported tag.
        """
        if tag == self.AREA_TAG:
            with self.lock:
                self.players.clear()
                self.buffs.clear()
                self.spawn_owners.clear()

            return True

        if tag == self.REMOVE_TAG and len(body) == 4:
            self.remove_entity(struct.unpack('<I', body)[0])
            return True

        if tag == self.DEATH_TAG and len(body) == self.DEATH_BODY_SIZE:
            self.remove_entity(struct.unpack_from('<I', body, 2)[0])
            return True

        if tag == self.BUFF_TAG:
            return self.read_buff(body)

        if tag != self.TAG or not body:
            return False

        count, offset = self.read_count(body)

        if not offset or len(body) < offset + count * 4:
            logging.error('Location body too short | count=%d | size=%d', count, len(body))
            return False

        ids = struct.unpack_from(f'<{count}I', body, offset)

        with self.lock:
            for entity_id in ids:
                if self.is_player(entity_id):
                    self.players[entity_id] = None

        return True

