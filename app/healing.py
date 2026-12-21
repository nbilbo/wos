# default.
import struct
from typing import Dict
from typing import Optional
from typing import Tuple


class Healing(object):
    """Decodes healing messages and tracks player healing information.
    """
    TAG = 99
    BODY_LENGTH = 13

    def __init__(self) -> None:
        """Initializes the healing tracker.

        Creates an empty dictionary to store the accumulated healing
        amounts for each player.

        The dictionary uses player IDs as keys and healing amounts
        as values.
        """
        self.players: Dict[int, int] = {}

    def clear(self) -> None:
        """Clears all accumulated player healing.
        """
        self.players.clear()

    def decode(self, tag: int, body: bytes) -> Optional[bytes]:
        """Checks whether the message belongs to the healing protocol.

        Args:
            tag: Message identifier used to determine its type.
            body: Raw message body.

        Returns:
            The original message body if the tag matches TAG.
            None if the message does not belong to the healing protocol.
        """
        if tag == self.TAG:
            return body

        return None


    def read(self, tag: int, body: bytes) -> Optional[Tuple[int, int, int, bool]]:
        """Decodes a healing message and extracts its information.

        The message body is expected to follow this structure:

            - Critical healing flag: 1 byte.
            - Healing amount: 4 bytes.
            - Target entity ID: 4 bytes.
            - Source player ID: 4 bytes.

        The integer values are encoded in little-endian format.

        Args:
            tag: Message identifier used to determine its type.
            body: Raw healing message body.

        Returns:
            A tuple containing:
                - Healing amount.
                - Target entity ID.
                - Source player ID.
                - Whether the healing was critical.

            None if the message has an invalid tag, an unexpected body
            length, or an invalid source ID or healing amount.
        """
        value = self.decode(tag, body)
        
        if value is None:
            return 

        if len(body) != self.BODY_LENGTH:
            return None

        crit = body[0] != 0

        amount, target, source = struct.unpack_from("<III", body, 1)

        if source == 0 or amount == 0:
            return None

        return amount, target, source, crit

