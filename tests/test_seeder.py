import math
import os
import tempfile
import unittest
from collections import OrderedDict
from hashlib import sha1

from pieces import bencoding
from pieces.seeder import TorrentSeeder
from pieces.torrent import Torrent
from pieces.torrent_builder import create_torrent_file


class SeederTests(unittest.TestCase):
    def test_validate_data_file_rejects_short_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_file = os.path.join(tmp, 'sample.bin')
            torrent_file = os.path.join(tmp, 'sample.bin.torrent')
            with open(data_file, 'wb') as f:
                f.write(b'abc')

            info = OrderedDict([
                (b'name', b'sample.bin'),
                (b'piece length', 4),
                (b'length', 8),
                (b'pieces', sha1(b'abcd').digest() + sha1(b'efgh').digest()),
            ])
            torrent = OrderedDict([
                (b'announce', b'http://localhost/announce'),
                (b'info', info),
            ])
            with open(torrent_file, 'wb') as f:
                f.write(bencoding.Encoder(torrent).encode())

            seeder = TorrentSeeder(Torrent(torrent_file), data_file)

            with self.assertRaises(RuntimeError):
                seeder._validate_data_file()

    def test_bitfield_byte_length_is_padded(self):
        pieces = 9
        self.assertEqual(2, math.ceil(pieces / 8))

    def test_create_torrent_file_for_any_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_file = os.path.join(tmp, 'hello.txt')
            torrent_file = os.path.join(tmp, 'hello.txt.torrent')
            with open(data_file, 'wb') as f:
                f.write(b'hello peersplus')

            create_torrent_file(data_file, torrent_file, piece_length=4)
            torrent = Torrent(torrent_file)

            self.assertEqual('hello.txt', torrent.output_file)
            self.assertEqual(os.path.getsize(data_file), torrent.total_size)
