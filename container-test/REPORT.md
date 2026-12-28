# Hemostat container test — 2026-12-27

## Result

Hemostat (Blood 0.0.23) tested in an isolated container on the Muse VM.
All checks pass inside the container, no network, non-root, no real
tools/secrets.

- `blood --version` — blood 0.0.23 (#304e45c1, store vintage #ce5d0f30)
- `blood check` — ok
- `blood lint` — ok: 0 lint findings
- `blood test` (native, Clang 23.1.8 + LLD) — 13 passed, 0 failed
- `blood test --engine vm` — 13 passed, 0 failed
- `blood build -o hemostat-bin-container` — ok, fresh binary 314,944 bytes,
  sha256 719ed5dac4153700c1f7286fc1db8afd102a2ff169ded7a9f0f31781c1c4bb6a
- Demo (fresh container-built binary): first=crashed-after-effect,
  resume=complete, completed=2, provider-effects=2, chain-valid=true,
  head-receipt-valid=true, replay-digest=726229661
- Outputs: hemostat-graph.svg sha256
  2b4b71bf0cc7b2eb59aeb8e7aae31de62455ca5d7df92e9c6fb0958c066178e5
  (matches shipped graph), hemostat-log.txt sha256
  a4337a25fbe581392302994733c05702c589d697739486e34d9406f381f32b76
- Network: loopback only (`lo` in /proc/net/dev), egress probe to
  1.1.1.1:443 unreachable as expected.
- Identity: uid=10001 gid=10001.

Full log: run-final.log in this directory.

## Image

Built offline `FROM scratch` (no base-image pull, no build network):
Blood 0.0.23 toolchain + Clang/LLD 23 + minimal shell/libs + Hemostat
source snapshot.

- Tag: hemostat-test:0.1.0
- Image ID: sha256:4288580f70554768c203eb76eade025352109bb6a44a01fe1d13d61767ed18a4
- Size: 809MB (mostly Blood std-store + LLVM libs)
- Arch/os: amd64/linux, USER 10001:10001, ENTRYPOINT /bin/bash /test.sh
- Dockerfile and test.sh in this directory. Image/context/rootfs were
  deleted after the run to avoid ~1.6GB of duplicate toolchain copies;
  rebuild from Dockerfile + context assembly described below.

## How it ran (VM limits)

- Stock docker.service fails in this VM: iptables/nft operation not
  permitted. Bridge-less dockerd works:
  `dockerd --iptables=false --ip6tables=false --bridge=none` with
  data-root under workspace (tmpfs /tmp is only 512M).
- `docker build --network=none` works. `docker run` fails in this VM:
  runc mount-namespace setns operation not permitted (nested container).
- Container therefore ran via bubblewrap on the exported image rootfs:
  user/net/pid/ipc/uts namespaces unshared, bind rootfs at /, tmpfs /tmp,
  minimal /dev, read-only bind of host /proc (Blood needs /proc/self/exe
  to locate its std-store; without it: "corrupt store: emitter at byte 0"),
  uid/gid 10001. No network namespace route: egress unreachable.
- VPS3 tailnet SSH attempt timed out on approval and was not retried;
  VPS3 run still needs Adam approval if wanted.

## Caveats

- Tested source snapshot copied 2026-12-27 18:35 UTC
  (kernel.blood/main.blood/package.blood + shipped hemostat-bin
  sha256 8bfc0e27764a08e6845b65e6118e7b6ed7485054e3794fb99aaf8df107af79fb).
  The hemostat directory changed during the test (workflow.blood,
  Dockerfile, new binary/log hashes appeared), so re-run against current
  source before treating this as proof for the newer tree.
- Host /proc was bound read-only into the container; pid namespace was
  unshared but /proc contents are the host's. Acceptable for this test,
  not a production isolation claim.
- Blood pre-alpha, unaudited crypto/TLS, fake connector only. Container
  proof does not make Hemostat safe to wire real tools.
- Native test/build need Clang 16+ and LLD in the image; without them
  Blood refuses native emit and only `--engine vm` tests run.
