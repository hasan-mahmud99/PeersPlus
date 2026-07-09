#
# PeersPlus - Minimal LAN seeder for single-file torrents
#

import asyncio
import logging
import os

import bitstring

from pieces.protocol import (BitField, Handshake, Interested, PeerStreamIterator,
                             Piece, ProtocolError, Request, Unchoke)
from pieces.tracker import _calculate_peer_id


class TorrentSeeder:
    """
    Minimal local seeder for test/LAN use.

    This does not announce to trackers. A downloader connects directly using
    the seeder's host and port.
    """
    def __init__(self, torrent, data_file, host='0.0.0.0', port=6889):
        self.torrent = torrent
        self.data_file = data_file
        self.host = host
        self.port = port
        self.peer_id = _calculate_peer_id()
        self.server = None

    async def start(self):
        self._validate_data_file()
        self.server = await asyncio.start_server(
            self._handle_peer, self.host, self.port)
        logging.info('Seeding %s on %s:%d', self.data_file, self.host, self.port)
        async with self.server:
            await self.server.serve_forever()

    def stop(self):
        if self.server:
            self.server.close()

    def _validate_data_file(self):
        if not os.path.isfile(self.data_file):
            raise FileNotFoundError(self.data_file)
        size = os.path.getsize(self.data_file)
        if size < self.torrent.total_size:
            raise RuntimeError(
                'Data file is smaller than torrent size: {} < {}'.format(
                    size, self.torrent.total_size))

    async def _handle_peer(self, reader, writer):
        peer = writer.get_extra_info('peername')
        logging.info('Peer connected: %s', peer)
        try:
            initial = await self._handshake(reader, writer)
            await self._send_bitfield(writer)
            await self._send_unchoke(writer)

            async for message in PeerStreamIterator(reader, initial):
                if type(message) is Interested:
                    logging.info('Peer is interested: %s', peer)
                elif type(message) is Request:
                    await self._send_piece(writer, message)
        except (ConnectionResetError, asyncio.CancelledError):
            logging.info('Peer disconnected: %s', peer)
        except Exception:
            logging.exception('Seeder error for peer %s', peer)
        finally:
            writer.close()
            await writer.wait_closed()

    async def _handshake(self, reader, writer):
        data = await reader.read(PeerStreamIterator.CHUNK_SIZE)
        request = Handshake.decode(data[:Handshake.length])
        if not request:
            raise ProtocolError('Unable to parse peer handshake')
        if request.info_hash != self.torrent.info_hash:
            raise ProtocolError('Handshake with invalid info_hash')

        writer.write(Handshake(self.torrent.info_hash, self.peer_id).encode())
        await writer.drain()
        logging.info('Handshake completed with peer')
        return data[Handshake.length:]

    async def _send_bitfield(self, writer):
        pieces = len(self.torrent.pieces)
        bitfield = bitstring.BitArray(length=pieces)
        bitfield.set(True)
        padding = (8 - (pieces % 8)) % 8
        if padding:
            bitfield.append(bitstring.BitArray(length=padding))
        writer.write(BitField(bitfield.bytes).encode())
        await writer.drain()

    async def _send_unchoke(self, writer):
        writer.write(Unchoke().encode())
        await writer.drain()

    async def _send_piece(self, writer, request):
        position = request.index * self.torrent.piece_length + request.begin
        with open(self.data_file, 'rb') as data:
            data.seek(position)
            block = data.read(request.length)
        writer.write(Piece(request.index, request.begin, block).encode())
        await writer.drain()
        logging.info('Uploaded piece=%d offset=%d bytes=%d',
                     request.index, request.begin, len(block))
