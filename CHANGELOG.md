# Changelog

## v0.1.2 development - review and hardening

- Require loopback CKPool-to-bridge RPC authentication with separate secret; reject missing/invalid auth and oversized input. Existing operator configuration must migrate before restart.
- Reject inconsistent AuxPoW metadata and compact target; reject negative child heights and suppress native duplicate-as-new solve accounting.
- Align example polling and documentation with Core v0.3.3 and distinguish the separate MiningHashPool services.
- Expand offline regression coverage; disclose the commitment cache and production-validation limitations.

## v0.1.1 - pinned VMESH development fee

- Lock the official AuxPoW bridge developer payout to
  `vm1qsfsgj70pdv86nguvexzvsflmcknz4lrsj87wx9` (1% of mainnet subsidy).
- Miner receives 99% of VMESH block subsidy plus all normal transaction fees.
- Follow mainnet subsidy halvings using integer arithmetic.
- Reject a mismatching legacy payout script at startup, rather than
  inadvertently redirecting the development fee.
- Add unit tests, AuxPoW self-test CI, and deployment documentation.
- Existing deployments must update their payout script before restarting;
  no services are automatically restarted by a repository commit.
## v0.1.0

Initial public VargaMesh CKPool source release.

- VargaMesh SHA256 Stratum integration
- VargaMesh per-user mining work support
- VargaMesh AuxPoW bridge
- public example configuration
- hardened systemd examples
- upstream licensing and attribution retained
