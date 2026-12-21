# default.
import struct
from typing import Dict
from typing import Optional
from typing import Tuple


class Spawn(object):
    """Decodes spawn messages and tracks entity ownership.

    Attributes:
        owners: Mapping of spawned entity IDs to their owner IDs.
    """
    TAG = 26
    MIN_BODY_LENGTH = 39

    def __init__(self) -> None:
        """Initializes the spawn ownership registry.
        """
        self.owners: Dict[int, int] = {}

    def clear(self) -> None:
        """Removes all registered entity ownership information.
        """
        self.owners.clear()

    def decode(self, tag: int, body: bytes) -> Optional[bytes]:
        """Checks whether the message contains spawn data.

        Args:
            tag: Message identifier.
            body: Raw message body.

        Returns:
            The original message body if the tag matches the spawn
            message identifier, or None otherwise.
        """
        if tag == self.TAG:
            return body

        return None

    def read(self, tag: int, body: bytes) -> Optional[Tuple[int, int, int]]:
        """Extracts spawn information and registers entity ownership.

        The message contains the entity type ID, entity ID, and owner ID
        at their respective offsets.

        Args:
            tag: Message identifier.
            body: Raw message body.

        Returns:
            A tuple containing the entity type ID, entity ID, and owner ID,
            or None if the message is invalid or has an unexpected tag.
        """
        value = self.decode(tag, body)

        if value is None:
            return 

        if len(value) < self.MIN_BODY_LENGTH:
            return None
        
        # < indicates little-endian.
        # H represents a 16-bit integer (2 bytes).
        # I represents a 32-bit integer (4 bytes).
        type_id = struct.unpack_from('<H', value, 0)[0]
        entity_id = struct.unpack_from('<I', value, 2)[0]
        owner_id = struct.unpack_from('<I', value, 35)[0]
        self.owners[entity_id] = owner_id

        return type_id, entity_id, owner_id

