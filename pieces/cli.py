#
# PeersPlus - BitTorrent learning client and LAN peer tester
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import argparse
import asyncio
import signal
import logging

from concurrent.futures import CancelledError

from pieces.torrent import Torrent
from pieces.client import TorrentClient
from pieces.seeder import TorrentSeeder
from pieces.torrent_builder import create_torrent_file


def _parse_peer(value):
    host, port = value.rsplit(':', 1)
    return host, int(port)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('torrent', nargs='?',
                        help='the .torrent to download')
    parser.add_argument('-v', '--verbose', action='store_true',
                        help='enable verbose output')
    parser.add_argument('--seed', action='store_true',
                        help='seed a completed local file over LAN')
    parser.add_argument('--file',
                        help='completed file to seed')
    parser.add_argument('--host', default='0.0.0.0',
                        help='host/IP to bind when seeding')
    parser.add_argument('--port', default=6889, type=int,
                        help='TCP port to use')
    parser.add_argument('--peer', action='append', default=[],
                        help='direct peer for LAN download, e.g. 192.168.1.5:6889')
    parser.add_argument('--create-torrent',
                        help='create a single-file .torrent for the given file')
    parser.add_argument('--output-torrent',
                        help='where to write the generated .torrent')

    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING)

    if args.create_torrent:
        output = args.output_torrent
        if not output:
            output = args.create_torrent + '.torrent'
        create_torrent_file(args.create_torrent, output)
        logging.info('Created torrent: %s', output)
        return

    if not args.torrent:
        parser.error('torrent is required unless --create-torrent is used')

    loop = asyncio.get_event_loop()
    torrent = Torrent(args.torrent)
    if args.seed:
        if not args.file:
            parser.error('--seed requires --file')
        client = TorrentSeeder(torrent, args.file, args.host, args.port)
    else:
        peers = [_parse_peer(peer) for peer in args.peer]
        client = TorrentClient(torrent, peers=peers)
    task = loop.create_task(client.start())

    def signal_handler(*_):
        logging.info('Exiting, please wait until everything is shutdown...')
        client.stop()
        task.cancel()

    signal.signal(signal.SIGINT, signal_handler)

    try:
        loop.run_until_complete(task)
    except CancelledError:
        logging.warning('Event loop was canceled')
