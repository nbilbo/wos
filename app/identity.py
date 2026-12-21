# default.
import json
import struct
from pathlib import Path
from typing import Dict
from typing import Optional
from typing import Tuple


class Identity(object):
    """Manage players informations.

    Decode identity-related messages from the game protocol and
    stores players name and class using json file.
    """
    PLAYER_ID_MIN = 0x00000100
    MAX_CLASS_ID = 20

    PLAYERS_NAME_FILE = Path('database') / Path('players_name.json')
    PLAYERS_CLASS_FILE = Path('database') / Path('players_class.json')
    CLASSES_FILE = Path('database') / Path('classes.json')

    def __init__(self) -> None:
        """Initializes the identity.
        """
        self.classes = self.load_classes()
        self.players_name = self.load_players_name()
        self.players_class = self.load_players_class()

    def load_classes(self) -> Dict:
        """Loads the avaliable class definitions.

        Returns:
            A dictionary containing class definitions.
            An empty dictionary if the file does not exist.
        """
        if not self.CLASSES_FILE.exists():
            return {}

        with self.CLASSES_FILE.open('r', encoding='utf-8') as file:
            return json.load(file)

    def load_players_name(self) -> Dict:
        """Load registered player names.

        Returns:
            A dictionary mapping player ids to their names.
            An empty dictionary if the file does not exist.
        """
        if not self.PLAYERS_NAME_FILE.exists():
            return {}

        with self.PLAYERS_NAME_FILE.open('r', encoding='utf-8') as file:
            return json.load(file)

    def load_players_class(self) -> Dict:
        """Load registered player classes.

        Returns:
            A dictionary mapping player ids to their classes.
            An empty dictionary if the file does not exist.
        """
        if not self.PLAYERS_CLASS_FILE.exists():
            return {}

        with self.PLAYERS_CLASS_FILE.open('r', encoding='utf-8') as file:
            return json.load(file)

    def save_players_name(self, players: Dict) -> None:
        """Saves registered player names to a json file.

        Args:
            players: Dictionary containing player ids and names.
        """
        with self.PLAYERS_NAME_FILE.open('w', encoding='utf-8') as file:
            json.dump(players, file, indent=4, ensure_ascii=False)

    def save_players_class(self, players: Dict) -> None:
        """Saves registered player classes to a json file.

        Args:
            players: Dictionary containing player ids and classes.
        """
        with self.PLAYERS_CLASS_FILE.open('w', encoding='utf-8') as file:
            json.dump(players, file, indent=4, ensure_ascii=False)

    def register_player(self, entity_id: int, entity_name: str) -> None:
        """Registers a player name if the identity data is valid.

        Invalid player ids and names are ignored. Existing entries
        are only saved when the registered name changes.

        Args:
            entity_id: Unique player entity identifier.
            entity_name: Player name to register.
        """
        if not self.is_player_id(entity_id) or self.ascii_name(entity_name.encode('utf-8')) is None:
            return

        entity_id = str(entity_id)

        if self.players_name.get(entity_id) == entity_name:
            return

        self.players_name[entity_id] = entity_name
        self.save_players_name(self.players_name)

    def register_player_class(self, entity_id: int, entity_class: int) -> None:
        """Registers a player class if the identity data is valid.

        Existing entries are only saved when the class changes.

        Args:
            entity_id: Unique player entity identifier.
            entity_class: Numeric identifier of the player class.
        """
        if not self.is_player_id(entity_id) or entity_class not in range(1, self.MAX_CLASS_ID + 1):
            return

        entity_id = str(entity_id)

        if self.players_class.get(entity_id) == entity_class:
            return 

        self.players_class[entity_id] = entity_class
        self.save_players_class(self.players_class)

    def is_player_id(self, entity_id: int) -> bool:
        """Checks whether an entity id matches the player id format.

        Args:
            entity_id: Entity identifier to validate.

        Returns:
            True if the id meets the player id conditions, otherwise False.
        """
        return (entity_id >> 24) == 0 and entity_id >= self.PLAYER_ID_MIN

    def ascii_name(self, body: bytes) -> Optional[str]:
        """Validates and decodes a player name encoded in ASCII.
        
        The name must start with ASCII letter, contain only printable 
        ASCII chacacters and have a sufficient number of aplhabetic chacacters.

        Args:
            body: Raw bytes containing the player name.

        Returns:
            The decoded player name if valid, otherwise None.
        """
        if not body:
            return None

        first = body[0]

        if not (65 <= first <= 90 or 97 <= first <= 122):
            return None

        alpha = 0

        for b in body:
            if b < 0x20 or b > 0x7E:
                return None

            if 65 <= b <= 90 or 97 <= b <= 122:
                alpha += 1

        if alpha < max(3, len(body) - 3):
            return None

        return body.decode("ascii")

    def read_varint(self, data: bytes, position: int = 0) -> Tuple[Optional[int], int]:
        """Reads a variable-length integer from a byte sequence.

        Args:
            data: Byte sequence containing the encoded integer.
            position: Starting position within the byte sequence.

        Returns:
            A tuple containing the decoded integer and the next position.
            Returns (None, 0) if the data ends before the integer is complete.
        """
        value = shift = 0

        while True:
            if position >= len(data):
                return None, 0

            byte = data[position]
            position += 1

            value |= (byte & 0x7F) << shift

            if not byte & 0x80:
                return value, position

            shift += 7

    def decode_tag_9(self, body: bytes) -> Optional[Tuple[int, str]]:
        """Decodes a tag 9 message containing a player name and entity ID.

        Args:
            body: Raw message body.

        Returns:
            A tuple containing the entity ID and player name,
            or None if the message is invalid.
        """
        # Smallest valid body: [name_length: 1 byte][name: 3 bytes][entity id: 4 bytes]
        if len(body) < 8:
            return None

        name_length = body[0]

        if name_length not in range(3, 21):
            return None

        if name_length + 5 != len(body):
            return None

        name = self.ascii_name(body[1:1 + name_length])

        if name is None:
            return None

        entity_id = struct.unpack_from('<I', body, 1 + name_length)[0]

        if not self.is_player_id(entity_id):
            return None

        return entity_id, name

    def decode_tag_10(self, body: bytes) -> Optional[Tuple[int, int]]:
        """Decodes a tag 10 message containing a player class.

        Args:
            body: Raw message body.

        Returns:
            A tuple containing the entity ID and class ID,
            or None if the message is invalid.
        """
        if len(body) != 12:
            return None

        entity_id = struct.unpack_from('<I', body, 0)[0]
        class_id = body[4]

        if not self.is_player_id(entity_id) or not 1 <= class_id <= self.MAX_CLASS_ID:
            return None

        return entity_id, class_id

    def decode(self, tag: int, body: bytes) -> Optional[Tuple[int, bytes]]:
        """Filters identity-related protocol messages.

        Args:
            tag: Protocol message identifier.
            body: Raw message body.

        Returns:
            A tuple containing the message tag and body if the tag
            is supported, otherwise None.
        """
        if tag in (9, 10, 207, 551, 554):
            return tag, body

        return None

    def read(self, tag: int, body: bytes) -> None:
        """Processes an identity-related protocol message.

        Decodes supported messages and registers player names or
        class identifiers when valid information is found.

        Args:
            tag: Protocol message identifier.
            body: Raw message body.
        """
        value = self.decode(tag, body)

        if value is None:
            return

        value_tag, value_body = value

        if value_tag == 9:
            player = self.decode_tag_9(value_body)

            if player is not None:
                entity_id, entity_name = player
                self.register_player(entity_id, entity_name)

        if value_tag == 10:
            player = self.decode_tag_10(value_body)

            if player is not None:
                entity_id, entity_class = player
                self.register_player_class(entity_id, entity_class)

