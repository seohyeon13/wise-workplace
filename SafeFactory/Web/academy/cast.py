"""Private one-player signalling for the existing Unreal Pixel Streaming 2 build.

The game and browser use distinct capabilities. Neither the media nor inputs
flow through Django. There is no general-purpose relay, STUN or remote server.
"""
from __future__ import annotations
import json
import secrets
from threading import RLock, Thread
from websockets.exceptions import ConnectionClosed
from websockets.sync.server import serve

class Signaller:
    def __init__(self, origin, trace=None):
        self.lock = RLock()
        self.origin = origin
        self.trace = trace
        self.streamer = None
        self.player = None
        self.name = ''
        self.number = 100
        self.answer_ready = False
        self.candidates = []
        self.linked = False
        self.closed = False
        self.paths = ('/streamer/' + secrets.token_urlsafe(24),
                      '/play/' + secrets.token_urlsafe(24))
        self.server = serve(self.handle, '127.0.0.1', 0, compression=None,
                            max_size=256 * 1024, close_timeout=1, open_timeout=6,
                            ping_interval=10, ping_timeout=18, server_header=None)
        base = f'ws://127.0.0.1:{self.server.socket.getsockname()[1]}'
        self.engine_url, self.browser_url = (base + p for p in self.paths)
        self.thread = Thread(target=self.server.serve_forever, daemon=True, name='field-webrtc')
        self.thread.start()

    @staticmethod
    def send(peer, kind, **data):
        if peer is not None:
            try:
                peer.send(json.dumps(dict(type=kind, **data), separators=(',', ':')))
            except ConnectionClosed:
                pass

    def unlink(self):
        if self.linked:
            self.linked = False
            self.send(self.streamer, 'playerDisconnected', playerId=str(self.number))

    def handle(self, peer):
        request = peer.request
        origins = request.headers.get_all('Origin')
        # libwebsockets may supply its own loopback Origin on Win64.
        self_origin = 'http://127.0.0.1:' + str(self.server.socket.getsockname()[1])
        engine = request.path == self.paths[0] and origins in ([], [self_origin], ['http://127.0.0.1'])
        client = request.path == self.paths[1] and origins == [self.origin]
        if self.trace:
            self.trace('open', engine, client, request.path == self.paths[0], str(origins)[:45])
        with self.lock:
            allowed = not self.closed and ((engine and not self.streamer) or
                                          (client and not self.player))
            if allowed:
                if engine:
                    self.streamer = peer
                else:
                    self.player = peer
        if not allowed:
            peer.close(1008, 'Not available')
            return
        try:
            self.send(peer, 'config', peerConnectionOptions={'iceServers': []}, protocolVersion='1.3.0')
            if engine:
                self.send(peer, 'identify')
            for chunk in peer:
                message = json.loads(chunk)
                if not isinstance(message, dict) or not isinstance(message.get('type'), str):
                    break
                with self.lock:
                    if self.closed or peer not in (self.streamer, self.player):
                        break
                    self.forward(peer, engine, message)
        except (ConnectionClosed, UnicodeError, ValueError, RecursionError):
            pass
        finally:
            if self.trace:
                self.trace('close', engine, peer.close_code)
            with self.lock:
                if self.player is peer:
                    self.unlink()
                    self.player = None
                if self.streamer is peer:
                    self.streamer = None
                    self.name = ''
                    self.unlink()
                    self.send(self.player, 'streamerList', ids=[])

    def forward(self, peer, engine, message):
        kind = message.pop('type')
        if self.trace:
            self.trace('UE' if engine else 'web', kind, tuple(message))
        if kind == 'ping':
            self.send(peer, 'pong', time=message.get('time', 0))
        elif engine and kind == 'endpointId':
            self.name = 'SafeFactory'
            self.send(peer, 'endpointIdConfirm', committedId=self.name)
            # The player requests the list on a timer. Sending a second,
            # unsolicited list can reset the peer during offer processing.
        elif not engine and kind == 'listStreamers':
            if not self.linked:
                self.send(peer, 'streamerList', ids=[self.name] if self.name else [])
        elif not engine and kind == 'subscribe':
            if not self.name or message.get('streamerId') != self.name:
                self.send(peer, 'subscribeFailed', message='Waiting for game')
            elif not self.linked:
                self.linked = True
                self.number += 1
                self.candidates.clear()
                self.answer_ready = False
                self.send(self.streamer, 'playerConnected', playerId=str(self.number),
                          dataChannel=True, sfu=False)
                self.send(peer, 'playerCount', count=1)
        elif not engine and kind == 'unsubscribe':
            self.unlink()
        elif self.linked and kind in ('offer', 'answer', 'iceCandidate'):
            if engine and str(message.get('playerId', self.number)) != str(self.number):
                return
            message = {k: v for k, v in message.items()
                       if k in ('sdp', 'candidate', 'sfu', 'minBitrateBps', 'maxBitrateBps', 'scalabilityMode')}
            # Some browsers process the offer asynchronously. Hold trickled
            # ICE until setRemoteDescription has completed, as confirmed by
            # the answer. Do not pass stale candidates to a rejoining tab.
            if engine and kind == 'offer':
                self.answer_ready = False
            if kind == 'iceCandidate' and not self.answer_ready:
                if len(self.candidates) < 96:
                    self.candidates.append((engine, message))
                return
            self.relay(engine, kind, message)
            if not engine and kind == 'answer':
                self.answer_ready = True
                for sender, candidate in self.candidates:
                    self.relay(sender, 'iceCandidate', candidate)
                self.candidates.clear()

    def relay(self, engine, kind, message):
        if engine:
            self.send(self.player, kind, **message)
        else:
            self.send(self.streamer, kind, playerId=str(self.number), **message)

    def close(self):
        with self.lock:
            if self.closed:
                return
            self.closed = True
            self.unlink()
            peers = (self.player, self.streamer)
        self.server.shutdown()
        for conn in peers:
            if conn is not None:
                conn.close(1001)
        self.thread.join(timeout=2)
