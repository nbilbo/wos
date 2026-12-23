# default.
import logging
import struct
import threading
from typing import Dict
from typing import Tuple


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

    def __init__(self) -> None:
        """Initializes an empty roster."""
        # A dictionary used as an ordered set of player ids.
        self.players: Dict[int, None] = {}

        # The sniffer thread writes and the main thread reads.
        self.lock = threading.Lock()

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

            return True

        if tag == self.REMOVE_TAG and len(body) == 4:
            entity_id = struct.unpack('<I', body)[0]

            with self.lock:
                self.players.pop(entity_id, None)

            return True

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
