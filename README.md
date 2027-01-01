# VargaMesh CKPool

<p align="center">
  <strong>SHA256 Stratum mining server and AuxPoW bridge for VargaMesh (VMESH).</strong>
</p>

<p align="center">
  CKPool · SHA256 · Stratum · AuxPoW · VargaMesh Core
</p>

---

## Overview

**VargaMesh CKPool** is the reference public mining-stack implementation used
to connect SHA256 miners to the **VargaMesh (VMESH)** network.

The stack combines a VargaMesh-modified CKPool-LHR source tree with the
VargaMesh AuxPoW bridge.

The bridge provides the compatibility layer between CKPool mining work and
VargaMesh Core's VMESH-specific mining RPC functionality.

| Project | Link |
| --- | --- |
| VargaMesh Website | https://vargamesh.com/ |
| VargaMesh Core | https://github.com/ati1993de/vargamesh-core |
| VargaMesh Desktop | https://github.com/ati1993de/vargamesh-desktop |
| VargaMesh Explorer | https://mempool.vargamesh.com/ |
| MiningHashPool (separate pool service) | https://mininghashpool.com/ |

---

## Architecture

```text
SHA256 Miner
     |
     | Stratum TCP
     | :3933
     v
VargaMesh CKPool
     |
     | local bridge RPC
     | :3932
     v
VargaMesh AuxPoW Bridge
     |
     | localhost JSON-RPC
     | :29667
     v
VargaMesh Core
     |
     | P2P :29666
     v
VargaMesh Mainnet
```

---

## Components

This repository contains:

- CKPool-LHR based SHA256 Stratum source
- VargaMesh-specific mining modifications
- VMESH per-user mining-work support
- VMESH commitment handling
- VargaMesh AuxPoW bridge
- example CKPool configuration
- example bridge configuration
- hardened systemd unit examples
- upstream licensing and attribution

---

## Default Example Ports

| Component | Address |
| --- | --- |
| Miner Stratum | `0.0.0.0:3933` |
| CKPool → AuxPoW Bridge | `127.0.0.1:3932` |
| VargaMesh Core RPC | `127.0.0.1:29667` |
| VargaMesh Core P2P | `29666/TCP` |

The VargaMesh Core RPC interface should remain bound to localhost. The bridge itself is restricted to `127.0.0.1` and requires separate Basic authentication from CKPool.

Do not expose Core RPC directly to the public Internet.

---

## Mining

A SHA256 miner normally connects to:

```text
stratum+tcp://YOUR_POOL_HOST:3933
```

The mining username is normally a valid VMESH payout address.

A worker suffix may be appended.

Example:

```text
vm1q...example.worker1
```

Miner password handling depends on the mining software and pool configuration.

### Alternative: MiningHashPool

[MiningHashPool](https://mininghashpool.com/) is a separate public SHA256d pool, not this CKPool software. Its [connection guide](https://mininghashpool.com/connect/) provides VMESH SOLO on Stratum V1 TCP port `4663` and authenticated encrypted Stratum V2 on port `5663`; its [Together VMESH](https://mininghashpool.com/together/vmesh/) mode uses separate ports `4773`/`5773` and a different direct-coinbase reward policy. See those sites for current pool fees and status. BTC SOLO and BCH SOLO are separately selectable networks. This repository’s synthetic parent exists only to prove VMESH child work; it neither submits a Bitcoin block nor provides a Bitcoin reward. A genuine BTC+VMESH merged pool is a distinct service.

---

## Fixed 1% VMESH development fee

The official VargaMesh AuxPoW bridge pays **1% of the VMESH mainnet block
subsidy** to the fixed development wallet:

`vm1qsfsgj70pdv86nguvexzvsflmcknz4lrsj87wx9`

Verified VMESH mainnet P2WPKH payout script:

`001482608979e16b0fa9a38cc984c827fbc5a62afc70`

At the current **25 VMESH** subsidy the VMESH child coinbase pays:

| Recipient | VMESH per block |
| --- | ---: |
| Miner | 24.75 |
| VargaMesh development | 0.25 |

Transaction fees stay with the miner. The fee is calculated from the
subsidy only, not from the full `coinbasevalue`; integer rounding floors
to whole satoshis. Subsequent block subsidies follow the 1,051,200-block
mainnet halving schedule.

**Avoid double fees:** Keep the VMESH CKPool example's `"donation": 0.0`.
That inherited setting applies to CKPool's **synthetic parent coinbase**,
not to the VMESH child coinbase created by the AuxPoW bridge. Do not
add another VMESH PPLNS or payout-accounting deduction on top of the
bridge's 1% developer allocation. Check all real deployment
configuration, payout scripts, and block outputs before restarting.

The destination and 1% rate are fixed in
`bridge/vargamesh-auxpow-bridge.py`. For backward compatibility,
`VMESH_DEVELOPER_PAYOUT_SCRIPT` and `--developer-payout-script` remain
supported, but **only with the exact fixed script**. A mismatching
configuration causes the bridge to **refuse startup**. Older running
installations that use another address must update their environment
file **before any restart**. GitHub changes do not update running
services automatically.

**Scope:** This fee applies to VMESH blocks mined using this official
AuxPoW bridge, not to independent miners or alternate pool software.
It is **not a VMESH network consensus change**. The public GPLv3
source can still be modified and rebuilt by third parties.
NestEx and other full nodes do not need to update for this pool-only change.

Offline verification:

```bash
python3 -m py_compile bridge/vargamesh-auxpow-bridge.py
python3 bridge/vargamesh-auxpow-bridge.py --self-test
python3 -m unittest discover -s tests -p 'test_bridge_*.py' -v
```

---

## Configuration

Example files are located under:

```text
config/
```

Available examples:

```text
config/ckpool-vmesh.conf.example
config/mining.env.example
config/bridge-rpc.secret.example
```

Never place production credentials into the repository.

---

## CKPool Configuration

Example:

```json
{
  "btcd": [
    {
      "url": "127.0.0.1:3932",
      "auth": "vmesh-ckpool",
      "pass": "CHANGE_ME_TO_A_LONG_RANDOM_SECRET",
      "notify": false
    }
  ],
  "btcaddress": "YOUR_VMESH_MINING_ADDRESS",
  "btcsig": "NEWCKPOOL For /VMESH/",
  "serverurl": [
    "0.0.0.0:3933"
  ],
  "mindiff": 1024,
  "startdiff": 1024,
  "highdiff": 1024,
  "maxdiff": 0,
  "allow_low_diff": false,
  "blockpoll": 100,
  "update_interval": 10,
  "nonce1length": 4,
  "nonce2length": 8,
  "version_mask": "1fffe000",
  "logdir": "/var/log/vargamesh-ckpool",
  "donation": 0.0
}
```

The example values are not production credentials. Use the actual CKPool `-B` SOLO mode as shown in the systemd example. `notify: false` is intentional: the bridge returns no ZMQ notification endpoints, so CKPool must poll the synthetic best hash (see `generator_getbest`); enabling notify without a separate verified notifier can delay tip changes.

### Bridge authentication migration (required before upgrading)

The bridge now rejects missing or incorrect CKPool Basic credentials and non-loopback binds. Do **not** restart an existing deployment with these files before scheduling and applying its configuration migration. Generate a **separate** random 32–64-character ASCII secret (for example 32 random bytes in hex), store it in `/etc/vargamesh/bridge-rpc.secret` with restricted permissions, and set `VMESH_BRIDGE_PASS_FILE` in the operator-owned environment file. Set CKPool `btcd[].auth` to `vmesh-ckpool` and `btcd[].pass` to exactly that secret. Never put Core's RPC credential in the CKPool config; it remains in `VMESH_RPC_PASS_FILE` independently. Test the two corresponding configs in isolation before any coordinated restart. Port `3932` is the documented default; direct CLI users who used the old implicit `49332` must pass their original port explicitly or migrate both endpoints together. The shell launcher requires the existing separate `MAINNET-LAUNCH-APPROVED` marker as before.

An authenticated loopback client may perform the limited mining RPC operations the bridge exposes; the credentials are not miner credentials. Do not proxy this endpoint onto the public network. The request size cap is 128 KiB for the synthetic coinbase-only RPC, and the HTTP socket has a ten-second read timeout. This is not a DDoS gateway.

---

## VargaMesh AuxPoW Bridge

The bridge sits between CKPool and VargaMesh Core.

It provides the VMESH-specific work flow required by the VargaMesh mining
stack.

The implementation includes support for VMESH-specific mining work and commitment handling. Core v0.3.3 provides the explicit `auxpow`, `auxpow_chainid`, `auxpow_childnonce`, and `auxpow_submit` fields; the bridge rejects missing or mismatched values, requires the AuxPoW version bit, and checks the compact target against `target`. VMESH mainnet uses chain ID and fixed child nonce `0x564d` (22093), ASERT/120-second block targets, 25 VMESH initial subsidy, halving every 1,051,200 blocks and 100-confirmation coinbase maturity; those are Core consensus rules, not synthetic parent rules.

Known operational limitation: this version has a 64-entry volatile per-commitment cache. Multiple distinct miners/templates or a restart can evict outstanding commitments before a candidate arrives. This is **not** a validated large-farm implementation; no capacity or loss-free claim is made. Do not increase the cap alone without a measured memory and job-lifetime review. CKPool inherited tests and the bridge fixture checks do not substitute for actual end-to-end hardware and native-node testing.

The bridge should normally be reachable only locally by CKPool.

---

## Build

The CKPool source remains compatible with the build process inherited from
CKPool-LHR.

Preserved upstream documentation:

- `UPSTREAM-README.md`
- `README-INSTALL-SCRIPT.md`

Typical Linux build requirements include:

- GCC / build-essential
- autoconf
- automake
- libtool
- pkg-config
- development libraries required by CKPool-LHR

Build out of a clean clone with `./autogen.sh`, `./configure`, `make -j2` and `make -C tests check` (the tracked `configure` alone cannot generate the ignored `tests/Makefile.in`). The test link currently requires `libcmocka-dev`; install the normal build dependencies in a dedicated build environment. The bundled Jansson source is built by configure. The top-level `make check` also invokes the vendored Jansson formatting check, which failed in CI before the CKPool C tests ran; the command above runs the CKPool C test suite directly and does not claim that external vendor formatting checks passed. Do not execute legacy installer scripts on production during a source review.

---

## systemd

Example units are provided under:

```text
systemd/
```

They are examples and should be reviewed before deployment.

The production operator remains responsible for:

- service user
- filesystem permissions
- configuration paths
- firewall rules
- RPC security
- log rotation
- monitoring

---

## Security

Never publish:

- RPC credentials
- RPC cookies
- bridge secrets
- wallet files
- wallet passwords
- WIF private keys
- seed material
- SSH private keys
- TLS private keys
- API credentials
- miner IP logs
- production `.env` files

See:

`SECURITY.md`

---

## Upstream

VargaMesh CKPool is based on:

https://github.com/Z3r0XG/ckpool-lhr

The VargaMesh development line was based on upstream commit:

```text
b51d54b448d50b3ec3399d48c647ef30b0f9cb2f
```

CKPool-LHR itself is derived from CKPool by Con Kolivas.

See:

`UPSTREAM.md`

---

## License

The CKPool-derived source remains distributed under the
**GNU General Public License version 3**.

See:

`COPYING`

Bundled third-party components retain their respective licenses.

---

## Status

Current public project status:

**v0.1.2 development / testing**

This repository is intended to make the VargaMesh mining stack reproducible
and auditable.

Operators should test configuration and mining behavior before using it in
production.

---

## Important Notice

Mining software interacts directly with consensus-critical infrastructure.

Always verify:

- VargaMesh Core version
- mining configuration
- payout address
- bridge configuration
- local RPC security
- firewall configuration

VargaMesh consensus behavior is defined by VargaMesh Core.
