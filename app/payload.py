# default.
import logging
from typing import Callable
from typing import Dict
from typing import List
from typing import Optional
from typing import Tuple

# third party.
from scapy import layers
from scapy.all import AsyncSniffer
from scapy.all import IP
from scapy.all import TCP

# local.
from app.settings import Settings


class Flow(object):
    """Stores the TCP reassembly state of a single connection.

    Attributes:
        expected: Next TCP sequence number expected in the stream.
        pending: Out-of-order TCP segments waiting for missing data.
        pending_bytes: Total number of bytes stored in pending segments.
        after_psh: Whether the next delivered data begins a new server send.
        gap: Whether data was lost immediately before the next delivered segment.
        last_seen: Capture timestamp of the most recently received packet.
    """
    def __init__(self, expected: int, after_psh: bool) -> None:
        """Initializes the state of a TCP connection.

        Args:
            expected: Initial TCP sequence number expected.
            after_psh: Whether the next segment begins a new server send.
        """
        # Next sequence number we expect to receive.
        self.expected = expected

        # Segments that arrived early: seq -> (data, psh, time).
        self.pending: Dict[int, Tuple[bytes, bool, float]] = {}
        self.pending_bytes = 0

        # True when the next segment starts a new "send" of the server,
        # which is where a message begins.
        self.after_psh = after_psh

        # True when bytes were lost right before the next delivered segment.
        self.gap = False

        self.last_seen = 0.0


class Payload(object):
    """Captures and reassembles server-to-client TCP payloads.

    The class captures TCP packets, organizes segments by sequence number,
    handles retransmissions and out-of-order delivery, and detects missing
    data before passing reconstructed payloads to the callback.
    """
    FIN = 0x01
    SYN = 0x02
    RST = 0x04
    PSH = 0x08

    MASK = 0xFFFFFFFF

    # How long (capture time, seconds) we wait for a missing segment
    # before we give up and declare the bytes as lost.
    GAP_TIMEOUT = 1.0
    MAX_PENDING_BYTES = 512 * 1024
    MAX_PENDING_SEGMENTS = 256

    MAX_FLOWS = 32
    FLOW_TTL = 300.0

    def __init__(self, callback: Optional[Callable] = None) -> None:
        """Initializes the packet capture and TCP reassembly state.

        Args:
            callback: Optional function called whenever reconstructed payload
                data is available.
        """
        self.callback = callback
        self.settings = Settings()
        self.sniffer: Optional[AsyncSniffer] = None
        self.flows: Dict[tuple, Flow] = {}

        # Counters, useful to see what is happening on the network.
        self.stats = {'segments': 0, 'retransmits': 0, 'out_of_order': 0, 'gaps': 0}

    def seq_diff(self, a: int, b: int) -> int:
        """Calculates the difference between two 32-bit TCP sequence numbers.

        Args:
            a: First TCP sequence number.
            b: Second TCP sequence number.

        Returns:
            Signed difference between the sequence numbers, accounting for
            sequence number wrap-around.
        """
        diff = (a - b) & self.MASK

        return diff - (1 << 32) if diff >= (1 << 31) else diff

    def deliver(self, flow: Flow, seq: int, data: bytes, psh: bool, ts: float, out: List) -> None:
        """Delivers an ordered TCP segment and updates the connection state.

        Args:
            flow: TCP connection whose state must be updated.
            seq: Sequence number of the delivered data.
            data: Ordered TCP payload bytes.
            psh: Whether the original segment has the PSH flag set.
            ts: Capture timestamp of the segment.
            out: List receiving the reconstructed segment information.
        """
        out.append((seq, data, flow.after_psh, flow.gap, ts))

        flow.gap = False
        flow.after_psh = psh
        flow.expected = (seq + len(data)) & self.MASK

    def drain(self, flow: Flow, out: List) -> None:
        """Processes pending TCP segments that can now be delivered in order.

        Segments are removed from the pending buffer when their sequence numbers
        match or overlap the next expected sequence number.

        Args:
            flow: TCP connection containing the pending segments.
            out: List receiving the reconstructed segment information.
        """
        while flow.pending:
            first = min(flow.pending, key=lambda s: self.seq_diff(s, flow.expected))
            delta = self.seq_diff(first, flow.expected)

            if delta > 0:
                break

            data, psh, ts = flow.pending.pop(first)
            flow.pending_bytes -= len(data)

            # Part (or all) of it may have been delivered already.
            skip = -delta

            if skip >= len(data):
                continue

            self.deliver(flow, flow.expected, data[skip:], psh, ts, out)

    def check_gap(self, flow: Flow, now: float, out: List) -> None:
        """Checks whether missing TCP segments should be considered lost.

        If a missing segment does not arrive within the configured timeout, or
        the pending buffer exceeds its limits, the stream advances to the next
        available segment and marks the resulting data as having a gap.

        Args:
            flow: TCP connection to inspect.
            now: Current packet capture timestamp.
            out: List receiving the reconstructed segment information.
        """
        if not flow.pending:
            return

        oldest = min(ts for _, _, ts in flow.pending.values())

        if (
            now - oldest <= self.GAP_TIMEOUT
            and flow.pending_bytes <= self.MAX_PENDING_BYTES
            and len(flow.pending) <= self.MAX_PENDING_SEGMENTS
        ):
            return

        first = min(flow.pending, key=lambda s: self.seq_diff(s, flow.expected))
        lost = self.seq_diff(first, flow.expected)

        self.stats['gaps'] += 1
        logging.error('TCP gap: %d bytes were not captured (packet loss), stream will resynchronise', lost)

        flow.expected = first
        flow.gap = True
        flow.after_psh = False

        self.drain(flow, out)

    def reassemble(self, flow: Flow, seq: int, data: bytes, psh: bool, now: float) -> List:
        """Reassembles TCP segments according to their sequence numbers.

        Handles retransmissions, partial overlaps, and out-of-order segments.
        Segments that cannot yet be delivered are stored in the pending buffer.

        Args:
            flow: TCP connection receiving the segment.
            seq: TCP sequence number of the incoming segment.
            data: TCP payload bytes.
            psh: Whether the incoming segment has the PSH flag set.
            now: Capture timestamp of the incoming segment.

        Returns:
            List of ordered segments ready to be delivered.
        """
        out: List = []
        delta = self.seq_diff(seq, flow.expected)

        if delta < 0:
            # Starts before what we expect: retransmission (or partial overlap).
            skip = -delta

            if skip >= len(data):
                self.stats['retransmits'] += 1
                return out

            data = data[skip:]
            seq = flow.expected
            delta = 0

        if delta > 0:
            # Early segment: something before it is missing, or it was reordered.
            self.stats['out_of_order'] += 1
            old = flow.pending.get(seq)

            if old is None or len(old[0]) < len(data):
                if old is not None:
                    flow.pending_bytes -= len(old[0])

                flow.pending[seq] = (data, psh, now)
                flow.pending_bytes += len(data)

        else:
            self.deliver(flow, seq, data, psh, now, out)

        self.drain(flow, out)
        self.check_gap(flow, now, out)

        return out

    def prune_flows(self, now: float) -> None:
        """Removes expired TCP connections when the flow limit is exceeded.

        Args:
            now: Current packet capture timestamp.
        """
        if len(self.flows) <= self.MAX_FLOWS:
            return

        old = [key for key, flow in self.flows.items() if now - flow.last_seen > self.FLOW_TTL]

        for key in old:
            del self.flows[key]

    def process_packet(self, packet: layers.l2.Ether) -> None:
        """Processes an incoming packet and delivers reconstructed payloads.

        Only TCP packets originating from the configured server port are processed.
        The method identifies connections, initializes their state, reassembles
        their payloads, and invokes the configured callback.

        Args:
            packet: Captured Ethernet packet containing IP and TCP layers.
        """
        if IP not in packet or TCP not in packet:
            return

        tcp = packet[TCP]

        if tcp.sport != self.settings.server_port:
            return

        ip = packet[IP]
        key = (ip.src, tcp.sport, ip.dst, tcp.dport)
        flags = int(tcp.flags)
        seq = int(tcp.seq)
        data = bytes(tcp.payload)
        now = float(packet.time)

        if flags & self.SYN:
            # New connection: start from scratch. The first data begins a message.
            self.flows[key] = Flow(expected=(seq + 1) & self.MASK, after_psh=True)
            self.flows[key].last_seen = now
            self.prune_flows(now)

            return

        flow = self.flows.get(key)

        if flow is None:
            if not data:
                return

            # The capture started in the middle of the connection:
            # we do not know where a message begins until a segment ends with PSH.
            flow = self.flows[key] = Flow(expected=seq, after_psh=False)

        flow.last_seen = now

        if data:
            self.stats['segments'] += 1
            chunks = self.reassemble(flow, seq, data, bool(flags & self.PSH), now)

            for chunk_seq, chunk, boundary, gap, ts in chunks:
                result = {
                    'payload_source_ip': ip.src,
                    'payload_source_port': tcp.sport,
                    'payload_destiny_ip': ip.dst,
                    'payload_destiny_port': tcp.dport,
                    'payload_seq': chunk_seq,
                    'payload_time': ts,
                    'payload_flags': tcp.flags,
                    'payload': chunk,
                    'payload_length': len(chunk),
                    # True when this chunk begins a new send of the server.
                    'payload_boundary': boundary,
                    # True when bytes were lost right before this chunk.
                    'payload_gap': gap
                }

                try:
                    if self.callback is not None:
                        self.callback(result)
                except Exception:
                    logging.exception('Erro ao processar pacote capturado')

        if flags & (self.FIN | self.RST):
            self.flows.pop(key, None)

    def start_sniffing(self) -> None:
        """Starts asynchronous network packet capture.

        Creates an AsyncSniffer instance configured with the capture filter and
        packet processing callback. Does nothing if the sniffer is already running.
        """
        if self.sniffer is not None and self.sniffer.running:
            return

        # No TCPSession: it hands retransmitted and out of order segments
        # to the application as if they were new data. The ordering is done here.
        self.sniffer = AsyncSniffer(
            filter=self.settings.sniff_filter,
            prn=self.process_packet,
            store=False
        )

        self.sniffer.start()

    def stop_sniffing(self) -> None:
        """Stops the asynchronous packet capture if it is running.
        """
        if self.sniffer is not None and self.sniffer.running:
            self.sniffer.stop()

