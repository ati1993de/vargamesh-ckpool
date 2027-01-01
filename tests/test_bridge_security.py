#!/usr/bin/env python3
"""Offline native-contract, duplicate and actual loopback HTTP regression gates."""
import base64
import http.client
import json
from pathlib import Path
import socket
import threading
import unittest
from test_bridge_fee import bridge, SCRIPT, MINER_SCRIPT, PARENT_SCRIPT


class BridgeSecurity(unittest.TestCase):
    def setUp(self):
        self.fake = bridge.FakeNode()
        self.core = bridge.BridgeCore(self.fake, SCRIPT, PARENT_SCRIPT)

    def test_native_contract_fail_closed(self):
        original = self.fake.call("getblocktemplate")
        self.core._validate_child_template(original)
        for field in ("auxpow", "auxpow_chainid", "auxpow_childnonce", "auxpow_submit"):
            bad = dict(original)
            del bad[field]
            with self.subTest(field=field), self.assertRaises(RuntimeError):
                self.core._validate_child_template(bad)
        for field, value in (("auxpow", False), ("auxpow_chainid",22094), ("auxpow_childnonce",0), ("auxpow_submit","submitauxblock"), ("target","ff"*32)):
            with self.subTest(field=field), self.assertRaises(RuntimeError):
                self.core._validate_child_template(dict(original, **{field:value}))
        for bits in (0x1d80ffff,0x00000000,0x2300ffff):
            with self.assertRaises(ValueError):
                bridge.bits_target(bits)
        self.assertEqual(bridge.bits_target(0x1d00ffff),0xffff<<208)

    def test_duplicate_after_restart_not_counted_as_new(self):
        state = self.core._build_user_state(self.fake.call("getblocktemplate"), MINER_SCRIPT, "fixture")
        cb = bridge.make_simple_coinbase(state["commitment"])
        parent = self.core.build_parent_template()
        prefix = (bridge.u32(parent["version"]) + bytes.fromhex(parent["previousblockhash"])[::-1]
                  + bridge.parse_tx(cb)["txid_raw"] + bridge.u32(parent["curtime"]) + bridge.u32(int(parent["bits"],16)))
        for nonce in range(1000):
            hdr = prefix + bridge.u32(nonce)
            if int.from_bytes(bridge.h256(hdr), "little") <= state["target"]:
                break
        else:
            self.fail("isolated easy-target fixture failed")
        self.fake.call = lambda method, params=None: "duplicate"
        self.assertEqual(self.core.submit_parent_block((hdr+bridge.compact(1)+cb).hex()), "duplicate-vmesh-child")
        self.assertEqual(self.core.forwarded_submits,1)

    def test_negative_height_is_rejected_without_hang(self):
        with self.assertRaises(ValueError):
            bridge.build_child_coinbase(dict(self.fake.call("getblocktemplate"),height=-3),MINER_SCRIPT,SCRIPT)

    def test_http_actual_loopback_ckpool_header_and_denials(self):
        class HTTPFixture(bridge.ThreadingHTTPServer):
            daemon_threads = True
        server = HTTPFixture(("127.0.0.1",0),bridge.Handler)
        server.core = self.core
        header = bridge.bridge_auth_value("0123456789abcdef"*3).decode("ascii")
        server.bridge_auth = header.encode("ascii")
        thread = threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            body=b'{"method":"getblocktemplate","params":[],"id":9}'
            # CKPool uses LF rather than CRLF, and expects line-terminated JSON.
            with socket.create_connection(server.server_address,timeout=3) as sock:
                sock.sendall(f"POST / HTTP/1.1\nAuthorization: {header}\nHost: 127.0.0.1\nContent-type: application/json\nContent-Length: {len(body)}\n\n".encode()+body)
                data=b""
                while True:
                    chunk=sock.recv(4096)
                    if not chunk: break
                    data+=chunk
                self.assertIn(b"HTTP/1.1 200 OK",data)
                payload=data.split(b"\r\n\r\n",1)[1]
                self.assertTrue(payload.endswith(b"\n"))
                self.assertEqual(json.loads(payload)["id"],9)
            for path,auth,length,status in (("/",None,None,401),("/","Basic bad",None,401),("/unexpected",header,None,404),("/",header,"999999",413),("/",header,"-1",400)):
                with self.subTest(path=path,status=status):
                    conn=http.client.HTTPConnection(*server.server_address,timeout=3)
                    headers={} if auth is None else {"Authorization":auth}
                    if length is not None: headers["Content-Length"]=length
                    try:
                        conn.request("POST",path,body=body,headers=headers)
                        self.assertEqual(conn.getresponse().status,status)
                    finally: conn.close()
        finally:
            server.shutdown(); server.server_close(); thread.join(timeout=3)
        for secret in ("", "CHANGE_ME_TO_A_LONG_RANDOM_SECRET","a"*65,"unicodeä"*5):
            with self.assertRaises(ValueError): bridge.bridge_auth_value(secret)


if __name__ == "__main__": unittest.main()
