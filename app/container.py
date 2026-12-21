# default.
import logging
import struct
from typing import List
from typing import Tuple

# third party.
import lz4.block

# local.
from app.message import Message


class Container(object):
    """Decodes compressed containers containing multiple game messages.
    """

    TAG = 492

    # No legitimate game message should decompress to more than this.
    # It also protects lz4 from absurd allocations (the C API takes a signed int).
    MAX_FINAL_SIZE = 4 * 1024 * 1024

    def lz4_block(self, source: bytes, final_size: int) -> bytes:
        """Decompresses an LZ4 block and validates its output size.

        Args:
            source: Compressed LZ4 block.
            final_size: Expected size of the decompressed data in bytes.

        Returns:
            The decompressed data.

        Raises:
            ValueError: If decompression fails or the resulting data
                does not match the expected size.
        """
        try:
            output = lz4.block.decompress(source, uncompressed_size=final_size)

        except (lz4.block.LZ4BlockError, OverflowError):
            raise ValueError('Could not decompress.')

        if len(output) != final_size:
            raise ValueError('Wrong size after decompress.')

        return output

    def read_number(self, body: bytes, position: int = 0) -> Tuple[int, int]:
        """Reads an unsigned variable-length integer.

        Each byte contributes seven bits to the resulting value.
        The highest bit indicates whether another byte follows.
        A maximum of five bytes is supported.

        Args:
            body: Raw data containing the encoded integer.
            position: Starting position within the data.

        Returns:
            A tuple containing:
                - The decoded integer.
                - The number of bytes consumed.

        Raises:
            ValueError: If the integer requires more than five bytes.
            IndexError: If the data ends before the integer is complete.
        """
        value = 0
        shift = 0

        for index in range(5):
            byte = body[position + index]
            value |= (byte & 0x7F) << shift

            if not (byte & 0x80):
                return value, index + 1

            shift += 7

        raise ValueError('Number too large.')

    def unpack(self, body: bytes) -> bytes:
        """Extracts and decompresses the LZ4 block from a container.

        The container is expected to follow this structure:
        [compressed block size: 1 to 5 bytes]
        [compressed block][decompressed size: 4 bytes].

        The compressed block size is encoded as a variable-length integer.
        The decompressed size is stored as a 4-byte unsigned integer
        in little-endian format.

        Args:
            body: Raw container data.

        Returns:
            The decompressed container data.

        Raises:
            ValueError: If the container layout is invalid, the expected
                decompressed size exceeds MAX_FINAL_SIZE, or decompression
                fails.
            IndexError: If the container data is incomplete.
        """
        size, size_bytes = self.read_number(body)

        # Validate the layout BEFORE reading the final size, otherwise
        # struct.unpack_from raises struct.error when the body is too short.
        if size_bytes + size + 4 != len(body):
            raise ValueError('Unexpected container layout.')

        block = body[size_bytes:size_bytes + size]
        final_size = struct.unpack_from('<I', body, size_bytes + size)[0]

        if final_size > self.MAX_FINAL_SIZE:
            raise ValueError(f'Invalid final size: {final_size}')

        return self.lz4_block(block, final_size)

    def read(self, body: bytes) -> List[Tuple[int, bytes]]:
        """Decodes all messages contained in a compressed container.

        First, decompresses the container data. Then, passes the resulting
        bytes to the Message parser to extract the individual messages.

        If the container is invalid or decompression fails, the original
        body is logged for later analysis and an empty list is returned.

        Args:
            body: Raw container data received from the game.

        Returns:
            A list of tuples containing:
                - The message tag.
                - The message body.

            Returns an empty list if the container cannot be decoded.
        """
        try:
            data = self.unpack(body)

        except (ValueError, IndexError) as error:
            # Keep the body so the bad packet can be analysed later.
            logging.error('Container rejected | %s | body=%s', error, body.hex())
            return []

        return Message().feed(data)
