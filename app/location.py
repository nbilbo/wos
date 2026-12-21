# default.
import logging
import time
import struct
import threading
from typing import List
from typing import Optional
from typing import Tuple


class Location:
    """Tracks players detected in location messages.
    """
    TAG = 25
    PLAYER_TTL = 10.0
    ROSTER_CLEAR_COUNT = 30
    PLAYER_ID_MIN = 0x00000100
    MAX_CLASS_ID = 20
    
    def __init__(self) -> None:
        """Initializes the location.

        Creates an empty dictionary to store player IDs and their
        last update timestamps.

        A thread lock is used to synchronize access to shared data
        between the packet sniffer and the main application thread.
        """
        self.players: Dict[int, float] = {}
        self.last_update: Optional[float] = None

        # The sniffer thread writes and the main thread reads/clears.
        self.lock = threading.Lock()

    def decode(self, tag: int, body: bytes) -> Optional[bytes]:
        """Checks whether the message belongs to the location protocol.

        Args:
            tag: Message identifier used to determine its type.
            body: Raw message body.

        Returns:
            The original message body if the tag matches TAG.
            None if the message does not belong to the location protocol.
        """
        if tag == self.TAG:
            return body

        return None

    def is_player(self, entity_id: int) -> bool:
        """Checks whether an entity ID matches the player ID format.

        A valid player ID must have its highest byte set to zero
        and must be greater than or equal to PLAYER_ID_MIN.

        Args:
            entity_id: Entity identifier to validate.

        Returns:
            True if the entity ID matches the player ID criteria.
            False otherwise.
        """
        return (entity_id >> 24) == 0 and entity_id >= self.PLAYER_ID_MIN
        # return entity_id != 0 and (entity_id >> 24) == 0 and entity_id >= self.PLAYER_ID_MIN
        # return True 

    def clear(self) -> None:
        """Clears the player roster after the inactivity timeout.

        Checks the elapsed time since the last location update.
        If the elapsed time reaches PLAYER_TTL, all tracked players
        are removed and the last update timestamp is reset.

        Access to shared data is protected by the thread lock.
        """
        with self.lock:
            if self.last_update is not None:
                now = time.monotonic()
                if now - self.last_update >= self.PLAYER_TTL:
                    self.players.clear()
                    self.last_update = None

    def get_players(self) -> Tuple[int, ...]:
        """Returns the IDs of all currently tracked players.

        Access to the player dictionary is protected by the thread lock.

        Returns:
            A tuple containing the IDs of tracked players.
        """
        with self.lock:
            return tuple(self.players.keys())

    def get_expired_players(self, now: float) -> List[int]:
        """Finds players whose last update exceeds the inactivity timeout.

        Args:
            now: Current monotonic timestamp used for comparison.

        Returns:
            A list containing the IDs of players whose last update
            is older than PLAYER_TTL.
        """
        return [entity_id for entity_id, last_seen in self.players.items() if now - last_seen > self.PLAYER_TTL]

    def read(self, tag: int, body: bytes) -> bool:
        """Processes a location message and updates the player roster.

        The message body is expected to follow this structure:

            - Player count: 1 byte.
            - Entity IDs: count consecutive unsigned 32-bit integers.

        Entity IDs are encoded in little-endian format.

        Before updating the roster, expired players are removed.
        If the number of received entities reaches ROSTER_CLEAR_COUNT,
        the existing roster is cleared before processing the new IDs.

        Only entity IDs accepted by is_player() are stored.

        Args:
            tag: Message identifier used to determine its type.
            body: Raw location message body.

        Returns:
            True if the message was accepted and processed.
            False if the message has an invalid tag or truncated body.
        """
        value = self.decode(tag, body)

        if not value:
            return False

        # Body: [count: 1 byte][count * 4 bytes of ids]. Ignore truncated bodies.
        count = value[0]

        if len(value) < 1 + count * 4:
            logging.error(
                'Location body too short | count=%d | size=%d | body=%s',
                count,
                len(value),
                value[:64].hex()
            )
            return False

        ids = struct.unpack_from(f"<{count}I", value, 1)

        with self.lock:
            now = time.monotonic()
            self.last_update = now
            expired = self.get_expired_players(now)

            for entity_id in expired:
                del self.players[entity_id]

            if count >= self.ROSTER_CLEAR_COUNT:
                self.players.clear()

            for entity_id in ids:
                if self.is_player(entity_id):
                    self.players[entity_id] = now

        return True

