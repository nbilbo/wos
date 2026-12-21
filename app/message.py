# default.
import logging
import time
from typing import Tuple
from typing import List
from typing import Optional


class Message(object):
    """Reconstructs and extracts complete messages from incoming data.
    """
    # A bigger message means the stream is out of sync (garbage was read as a size).
    MAX_MESSAGE_SIZE = 1 << 20

    def __init__(self) -> None:
        """Initializes the message parser.

        Each game message follows this structure:
        [tag][size][body].

        Incoming data may contain multiple messages, and a single
        message may be split across multiple TCP packets.

        A buffer is used to accumulate incoming bytes until complete
        messages can be extracted.

        Attributes:
            last_progress: Monotonic timestamp of the last buffer progress.
            buffer: Stores incoming bytes that have not yet been processed.
            broken: Indicates whether the buffer was discarded because
                    the message stream became unsynchronized.
        """
        self.buffer = bytearray()

        # True after the buffer was discarded because the stream was out of sync.
        self.broken = False

        # Last moment the buffer moved forward (monotonic clock).
        self.last_progress = time.monotonic()

    def reset(self) -> None:
        """Clears the buffer and resets its progress timestamp.

        Removes all pending data and updates last_progress to the
        current monotonic timestamp.
        """
        self.buffer.clear()
        self.last_progress = time.monotonic()

    def is_stalled(self, timeout: float) -> bool:
        """Checks whether an incomplete message has stopped progressing.

        A message is considered stalled when the buffer contains
        pending data and the elapsed time since the last progress
        exceeds the specified timeout.

        Args:
            timeout: Maximum allowed inactivity time in seconds.

        Returns:
            True if the buffer contains pending data and has exceeded
            the timeout. False otherwise.
        """
        return bool(self.buffer) and (time.monotonic() - self.last_progress) > timeout

    def read_number(self, position: int) -> Optional[Tuple[int, int]]:
        """Reads an unsigned variable-length integer from the buffer.

        Each byte contributes seven bits to the resulting value.
        The highest bit indicates whether another byte follows.
        A maximum of five bytes is supported.

        Args:
            position: Starting position within the buffer.

        Returns:
            A tuple containing:
                - The decoded integer.
                - The number of bytes consumed.

            None if the buffer does not contain enough bytes to
            complete the integer.

        Raises:
            ValueError: If the integer requires more than five bytes.
        """
        value = 0
        shift = 0

        for index in range(5):
            if (position + index) >= len(self.buffer):
                return None

            # Remove the bit that represents continuity.
            # Reconstruct the number.
            # Combine with the value already calculated.
            # Check if the number has ended.

            byte = self.buffer[position + index]
            value = value | (byte & 0x7F) << shift

            if not (byte & 0x80):
                return value, index + 1

            shift = shift + 7

        raise ValueError('number too large: bytes have gone out of sync')

    def feed(self, data: bytes) -> List[Tuple[int, bytes]]:
        """Adds incoming data to the buffer and extracts complete messages.

        The method appends new bytes to the internal buffer and attempts
        to reconstruct messages following this structure:
        [tag][size][body].

        Both tag and size are encoded as unsigned variable-length integers.

        Incomplete messages remain in the buffer until more data arrives.
        If an invalid or excessively large message size is detected,
        the buffer is discarded to prevent further desynchronization.

        Args:
            data: New bytes received from the network.

        Returns:
            A list of complete messages. Each message is represented
            by a tuple containing:
                - The message tag.
                - The message body.

            Returns an empty list if no complete messages are available
            or if the stream becomes unsynchronized.
        """
        now = time.monotonic()

        if not self.buffer:
            self.last_progress = now

        self.buffer += data
        messages = []
        position = 0

        while True:
            try:
                # Tag value and how many bytes it occupies.
                tag = self.read_number(position)
                if tag is None: break

                # Value of 'size' and how many bytes it occupies.
                size = self.read_number(position + tag[1])
                if size is None: break

                if size[0] > self.MAX_MESSAGE_SIZE:
                    raise ValueError(f'message too large: {size[0]} bytes')

            except ValueError as error:
                logging.error(
                    'Message stream out of sync, buffer discarded | %s | buffer=%d bytes | head=%s',
                    error,
                    len(self.buffer),
                    bytes(self.buffer[position:position + 32]).hex()
                )
                self.buffer.clear()
                self.broken = True

                return messages

            # Calculating the start and end of the message.
            start = position + tag[1] + size[1]
            end = start + size[0]
            if end > len(self.buffer): break

            # Adding the new message and updating the position.
            message = (tag[0], bytes(self.buffer[start:end]))
            messages.append(message)
            position = end

        # removing the messages that have already been identified.
        del self.buffer[:position]

        if position > 0 or not self.buffer:
            self.last_progress = now

        return messages

