"""The certificate roots a built keel carries, added to the ones the machine has.

Python verifies an HTTPS answer against the roots it is handed, and a keel built into an executable is
handed what the machine it runs on happens to hold. On Windows that is the system store, and a new Windows
holds almost none of it: the rest are fetched one at a time, the first time a Windows program meets a
certificate that needs one — and Python never asks. So on a machine nobody has browsed on yet, every fetch
the board makes — the language index, Node, Git, an agent's archive — failed with `CERTIFICATE_VERIFY_FAILED:
unable to get local issuer certificate`, and with Node not fetched no agent could be launched either.

The executable therefore carries Mozilla's roots, as the `certifi` package publishes them, and `install`
adds them to every HTTPS request this process makes. Added, not put in place of: the machine's own store is
read first, as before, so a root an organisation installed for its proxy still counts, and `SSL_CERT_FILE`
still names one more. Nothing is set in the environment, so no child of the board is given a bundle it did
not ask for.

`certifi` is in the build's pins and not in the keel's dependencies. A keel installed with pip runs on a
Python somebody installed, with whatever roots that Python has, and imports nothing new: where `certifi` is
not there, `install` carries nothing.

**On a Mac the machine's store is the keychain, and OpenSSL never reads it.** A Python that is not Apple's
own verifies against `/etc/ssl/cert.pem` alone, so the root an organisation installed for its proxy — which
macOS puts in the System keychain, where Safari, `curl` and Apple's Python all find it — did not count after
all. A self-hosted Gitea behind such a proxy answered `curl` and refused the keel: the probe that asks a
remote's host whether it is a Gitea failed on its certificate, read as "no forge handles this host", and the
project's first merge was refused hours later. So `install` also adds what an administrator put in the System
keychain (`keychain`), asked of `/usr/bin/security` once, whether or not `certifi` is carried. A person's own
login keychain is not read: what one account trusts is not what the machine does.
"""
from __future__ import annotations

import contextlib
import importlib
import ssl
import subprocess
import sys
from pathlib import Path

#: Where an administrator's roots are kept on a Mac, and the program that reads them out as PEM.
KEYCHAIN = "/Library/Keychains/System.keychain"
SECURITY = "/usr/bin/security"


def carried() -> Path | None:
    """The bundle of roots this keel carries, or None where it carries none."""
    try:
        # By name: it is in the executable's build and nowhere else, so its absence is not a fault.
        certifi = importlib.import_module("certifi")
    except ImportError:
        return None
    bundle = Path(certifi.where())
    return bundle if bundle.is_file() else None


def keychain() -> str:
    """The certificates in a Mac's System keychain, as PEM; `""` on any other machine and on any failure —
    no keychain, no `security`, an answer that takes too long — which leaves the roots there were before."""
    if sys.platform != "darwin" or not Path(KEYCHAIN).is_file():
        return ""
    try:
        done = subprocess.run([SECURITY, "find-certificate", "-a", "-p", KEYCHAIN], capture_output=True,
                              text=True, timeout=5, check=False)
    except (OSError, subprocess.SubprocessError):
        return ""
    return done.stdout if done.returncode == 0 and "BEGIN CERTIFICATE" in done.stdout else ""


def context(bundle: Path | None, more: str = "") -> ssl.SSLContext:
    """A verifying context holding the machine's roots and, beside them, the ones in `bundle` and the PEM in
    `more`. Either that cannot be read leaves the machine's roots alone, which is what there was before."""
    made = ssl.create_default_context()
    if bundle is not None:
        with contextlib.suppress(OSError, ssl.SSLError):
            made.load_verify_locations(cafile=str(bundle))
    if more:
        with contextlib.suppress(OSError, ssl.SSLError, ValueError):
            made.load_verify_locations(cadata=more)
    return made


def install() -> bool:
    """Have every HTTPS request this process makes without a context of its own verify against the carried
    roots and a Mac's System keychain as well. True where there was anything to add.

    `ssl._create_default_https_context` is the name `http.client` asks for a context by, and the one PEP 476
    gives for changing what a whole process trusts. Every fetch in the keel goes through it — `urlopen` and
    `build_opener` alike — so this is said once, at the door, and no fetch has to remember to say it.
    """
    bundle = carried()
    held = keychain()  # asked once: a child process a request is too many
    if bundle is None and not held:
        return False

    def carrying() -> ssl.SSLContext:
        return context(bundle, held)

    ssl._create_default_https_context = carrying  # type: ignore[assignment]  # noqa: SLF001 — PEP 476's own hook
    return True
