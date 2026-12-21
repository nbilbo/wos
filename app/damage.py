# default.
import struct
from typing import Dict
from typing import Optional
from typing import Tuple


class Damage(object):
    """Tracks and decodes player damage information.
    """
    TAG = 427
    BODY_LENGTH = 13

    def __init__(self) -> None:
        """Initializes the damage.

        Creates an empty dictionary to store the accumulated damage
        dealt by each player.

        The dictionary uses player IDs as keys and damage amounts
        as values.
        """
        self.players: Dict[int, int] = {}

    def clear(self) -> None:
        """Clears all accumulated player damage.

        Removes every player entry from the damage tracker.
        """
        self.players.clear()

    def decode(self, tag: int, body: bytes) -> Optional[bytes]:
        """Checks whether the message belongs to the damage protocol.

        Args:
            tag: Message identifier used to determine its type.
            body: Raw message body.

        Returns:
            The original message body if the tag matches TAG.
            None if the message does not belong to the damage protocol.
        """
        if tag == self.TAG:
            return body

        return None


    def read(self, tag: int, body: bytes) -> Optional[Tuple[int, int, int]]:
        """Decodes a damage message and updates the player's total damage.

        The message body is expected to contain three consecutive
        unsigned 32-bit integers followed by one additional byte:

            - Damage amount.
            - Attacker player ID.
            - Target entity ID.

        All integers are encoded in little-endian format.

        Args:
            tag: Message identifier used to determine its type.
            body: Raw damage message body.

        Returns:
            A tuple containing:
                - Damage amount.
                - Attacker player ID.
                - Target entity ID.

            None if the message has an invalid tag, an unexpected body
            length, or an invalid attacker ID.
        """
        value = self.decode(tag, body)
        
        if value is None:
            return None

        if len(value) != self.BODY_LENGTH:
            return 

        # III represents three consecutive integers.
        # < indicates little-endian.
        # 0 indicates that reading begins at the first byte.
        amount, attacker, target = struct.unpack_from('<III', value, 0)

        if attacker == 0:
            return

        self.players[attacker] = self.players.get(attacker, 0) + amount

        return amount, attacker, target

