#
# PeersPlus - Single-file torrent metadata builder
#

import os
from collections import OrderedDict
from hashlib import sha1

from pieces import bencoding


DEFAULT_PIECE_LENGTH = 256 * 1024
DEFAULT_ANNOUNCE = 'http://peersplus.local/announce'


def create_torrent_file(data_file, torrent_file, announce=DEFAULT_ANNOUNCE,
                        piece_length=DEFAULT_PIECE_LENGTH):
    if not os.path.isfile(data_file):
        raise FileNotFoundError(data_file)

    pieces = bytearray()
    with open(data_file, 'rb') as f:
        while True:
            piece = f.read(piece_length)
            if not piece:
                break
            pieces.extend(sha1(piece).digest())

    info = OrderedDict([
        (b'name', os.path.basename(data_file).encode('utf-8')),
        (b'piece length', piece_length),
        (b'length', os.path.getsize(data_file)),
        (b'pieces', bytes(pieces)),
    ])
    meta = OrderedDict([
        (b'announce', announce.encode('utf-8')),
        (b'created by', b'PeersPlus'),
        (b'info', info),
    ])

    os.makedirs(os.path.dirname(os.path.abspath(torrent_file)), exist_ok=True)
    with open(torrent_file, 'wb') as f:
        f.write(bencoding.Encoder(meta).encode())
    return torrent_file
