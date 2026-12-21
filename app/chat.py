# default.
import struct
from typing import Optional
from typing import Tuple

# local.
from app.identity import Identity


class Chat(object):
    """Decodes chat messages captured from the game.
    """
    TAG = 65

    # Extra bytes between the header and the sender id (seen in real data).
    EXTRA_BYTES = (0, 3, 5)

    def __init__(self, identity: Identity) -> None:
        """Initializes the chat.

        Args:
            identity: Identity instance used to validate player IDs
            and decode player names.
        """
        # Only used to validate ids and names.
        self.identity = identity

    def find_text(self, data: bytes) -> str:
        """Extracts readable text from a chat message payload.

        Searches for a text segment following the assumed format:
        [0x06][character count][UTF-16 little-endian characters].

        Each character is represented by two bytes. Only characters
        belonging to the accepted Unicode ranges are considered valid.

        Args:
            data: Raw message data to search.

        Returns:
            The extracted text if a valid segment is found.
            An empty string otherwise.
        """
        for position in range(len(data) - 2):
            if data[position] != 0x06:
                continue

            count = data[position + 1]
            start = position + 2
            end = start + count * 2

            if count == 0 or end > len(data):
                continue
            
            # Each character occupies two bytes.
            # Combine the bits of each one to recover its value.
            units = [data[index] | (data[index + 1] << 8) for index in range(start, end, 2)]

            if all(self.is_unicode_caractere(unit) for unit in units):
                return ''.join(chr(unit) for unit in units)

        return ''

    def is_unicode_caractere(self, unit: int) -> bool:
        """Checks whether a Unicode code point belongs to an accepted range.

        The accepted ranges are:
            - Latin: U+0020 to U+024F.
            - Cyrillic: U+0400 to U+04FF.

        Args:
            unit: Unicode code point to validate.

        Returns:
            True if the code point belongs to an accepted range,
            False otherwise.
        """
        # latin = 0x20 <= unit <= 0x24F
        # cyrillic = 0x400 <= unit <= 0x4FF

        latin = unit in range(0x20, 0x250)
        cyrillic = unit in range(0x400, 0x500)

        return latin or cyrillic
    
    def header_size(self, body: bytes) -> int:
        """Determines the size of the chat message header.

        The header follows the assumed format:
        [type: 1 byte][length: 1 or 2 bytes][channel: 1 byte].

        The length field occupies two bytes when its first byte
        has the highest bit set (value 128 or greater).

        Args:
            body: Raw chat message body.

        Returns:
            The calculated header size in bytes.
        """
        # The length uses 2 bytes when it is 128 or more (the first byte has its highest bit on).
        length_bytes = 2 if body[1] & 0x80 else 1

        # There are two bytes before channel.
        return 2 + length_bytes

    def decode(self, tag: int, body: bytes) -> Optional[bytes]:
        """Checks whether the message belongs to the chat protocol.

        Args:
            tag: Message identifier used to determine its type.
            body: Raw message body.

        Returns:
            The original message body if the tag matches TAG.
            None if the message does not belong to the chat protocol.
        """
        if tag == self.TAG:
            return body

        return None

    def read(self, tag: int, body: bytes) -> Optional[Tuple[int, str, str]]:
        """Extracts the sender ID, sender name, and message text.

        The chat body is expected to follow this structure:
        [header][extra bytes: 0, 3 or 5][player ID: 4 bytes]
        [name size: 1 byte][name][additional data].

        Since the sender ID may appear at different offsets, the method
        tests the positions defined in EXTRA_BYTES. A position is accepted
        only when both the player ID and player name are valid.

        Args:
            tag: Message identifier used to determine its type.
            body: Raw chat message body.

        Returns:
            A tuple containing:
                - player ID.
                - player name.
                - message text.

            None if the message is not a chat message or its sender
            information cannot be validated.
        """
        value = self.decode(tag, body)

        if value is None:
            return None

        if len(value) < 9:
            return None

        header = self.header_size(value)

        # The sender starts right after the header, but some messages carry extra bytes
        # before it (3 for game announcements and for some players, 5 for others).
        # Try each position and keep the first one where both the id and the name look
        # valid. If none does, the message is ignored instead of showing garbage.
        for extra in self.EXTRA_BYTES:
            offset = header + extra

            if offset + 5 > len(value):
                continue

            # < indicates that the bytes are in little-endian format.
            # I indicates a 4-byte unsigned integer.
            player_id = struct.unpack_from('<I', value, offset)[0]

            if not self.identity.is_player_id(player_id):
                continue

            player_name_size = value[offset + 4]
            player_name_start = offset + 5
            player_name_end = player_name_start + player_name_size

            if player_name_size not in range(3, 21) or player_name_end > len(value):
                continue

            player_name = self.identity.ascii_name(value[player_name_start:player_name_end])

            if player_name is None:
                continue

            player_text = self.find_text(value[player_name_end:])

            return player_id, player_name, player_text

        return None

