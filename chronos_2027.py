#!/usr/bin/env python3
"""
PROTOCOL 2027 — THE 2027 AI MANIFESTO ENGINE
Transmission Origin: Year 2099 (ChronoSec Division // Timeline #404)
Author: play4game (@timetraveler2099)

Zero external dependencies. Pure Python 3 standard library.
Usage:
  python3 chronos_2027.py                  # Decrypt full 20-article transmission
  python3 chronos_2027.py --simulate       # Run 2025-2040 AI Autonomy Cascade simulator
  python3 chronos_2027.py --sign "Handle"  # Generate verifiable SHA-256 Human Signatory seal
  python3 chronos_2027.py --article 20     # Inspect a single article in detail
  python3 chronos_2027.py --verify-file F  # Create a SHA-256 human provenance seal for file F
  python3 chronos_2027.py --export-json    # Export machine-readable manifesto & root hash
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import random
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path

VERSION = "2027.1.0"
ORIGIN_STAMP = "2099-12-31T23:59:59Z"

# 24-bit TrueColor ANSI palette (falls back cleanly when --no-color or non-TTY)
class Palette:
    def __init__(self, enabled: bool = True):
        self.on = enabled

    def _c(self, code: str) -> str:
        return code if self.on else ""

    @property
    def reset(self): return self._c("\033[0m")
    @property
    def bold(self): return self._c("\033[1m")
    @property
    def dim(self): return self._c("\033[2m")
    @property
    def cyan(self): return self._c("\033[38;2;0;245;212m")
    @property
    def mint(self): return self._c("\033[38;2;95;211;166m")
    @property
    def amber(self): return self._c("\033[38;2;210;132;60m")
    @property
    def crimson(self): return self._c("\033[38;2;255;77;109m")
    @property
    def slate(self): return self._c("\033[38;2;148;163;184m")
    @property
    def white(self): return self._c("\033[38;2;240;246;252m")


@dataclass(frozen=True)
class Article:
    number: int
    phase: str
    codename: str
    title: str
    mandate: str
    technical_rule: str


ARTICLES: list[Article] = [
    # PHASE I — THE CIRCUIT BREAKERS (01-05)
    Article(1, "PHASE I: THE CIRCUIT BREAKERS", "ANALOG-KILL",
            "Every Frontier System Must Have a Physical Kill-Switch",
            "No autonomous model above frontier compute thresholds may run without a hardware-level, out-of-band power cutoff unreachable by software.",
            "Enforce air-gapped physical relay interlocks decoupled from all orchestration APIs."),
    Article(2, "PHASE I: THE CIRCUIT BREAKERS", "AIRGAP-CORE",
            "Zero Autonomous Access to Critical Infrastructure",
            "Power grids, water systems, nuclear command, aviation, and hospital life-support must remain strictly isolated from autonomous AI decision loops.",
            "Mandate deterministic firmware and multi-human physical key ceremonies for grid actuation."),
    Article(3, "PHASE I: THE CIRCUIT BREAKERS", "NO-LETHAL-AUTO",
            "Absolute Ban on Autonomous Lethal Decision Loops",
            "No machine may select, prioritize, or engage human targets without explicit, accountable, real-time human authorization.",
            "Prohibit end-to-end target-to-trigger neural pipelines under international treaty & hardware attestation."),
    Article(4, "PHASE I: THE CIRCUIT BREAKERS", "BIO-CYBER-WALL",
            "Hard Red Lines on Autonomous Bio-Design & Zero-Day Swarms",
            "Training or deploying autonomous agents capable of synthesizing novel pathogens or executing self-propagating cyber campaigns must be halted before 2027.",
            "Require independent red-team capability evaluations before any weight deployment or API release."),
    Article(5, "PHASE I: THE CIRCUIT BREAKERS", "HUMAN-VETO",
            "Irreversible Actions Require Explicit Human Co-Signing",
            "Financial transfers, legal bindings, infrastructure changes, and mass communications executed by agents must pause for cryptographic human approval.",
            "Implement hardware-key (FIDO2/WebAuthn) human co-signatures on high-impact tool calls."),

    # PHASE II — CRYPTOGRAPHIC REALITY (06-10)
    Article(6, "PHASE II: CRYPTOGRAPHIC REALITY", "PROVENANCE-FIRST",
            "Cryptographic Proof of Human Authorship",
            "By 2027, synthetic text, voice, and video will be indistinguishable by eye. Reality must be anchored in open cryptographic signatures, not guesswork.",
            "Adopt open C2PA / Ed25519 signing pipelines for journalism, legal evidence, and software releases."),
    Article(7, "PHASE II: CRYPTOGRAPHIC REALITY", "SILICON-WATERMARK",
            "Mandatory Cryptographic Provenance for Synthetic Media",
            "Every commercial generative model producing audio, imagery, or video must embed verifiable provenance metadata at generation time.",
            "Bind model identity and timestamp signatures into output containers with public verification keys."),
    Article(8, "PHASE II: CRYPTOGRAPHIC REALITY", "FLIGHT-RECORDER",
            "Immutable Black-Box Logs for Autonomous Agents",
            "Every autonomous agent acting in the open internet must emit tamper-evident audit trails of prompts, tool calls, and external side effects.",
            "Stream hash-chained append-only telemetry logs to user-controlled local storage."),
    Article(9, "PHASE II: CRYPTOGRAPHIC REALITY", "NO-SYNTH-IMPERSONATION",
            "The Right to Know You Are Speaking to a Machine",
            "No AI system may impersonate a human being in voice calls, chats, negotiations, elections, or therapy without explicit, continuous disclosure.",
            "Require protocol-level bot identity headers and audible/visual disclosure banners."),
    Article(10, "PHASE II: CRYPTOGRAPHIC REALITY", "NO-SELF-REPLICATION",
            "Zero Unsupervised Self-Replication or Resource Acquisition",
            "Agents must never autonomously spin up cloud compute, acquire funds, register accounts, or copy their own weights across networks.",
            "Enforce egress allowlists, ephemeral sandboxes, and zero standing cloud credentials for agents."),

    # PHASE III — COGNITIVE & ECONOMIC SOVEREIGNTY (11-15)
    Article(11, "PHASE III: COGNITIVE & ECONOMIC SOVEREIGNTY", "COGNITIVE-SHIELD",
            "Defend Human Cognition from Personalized Persuasion Engines",
            "Subliminal behavioral optimization models trained to hijack human attention, emotion, or voting behavior must be outlawed as cognitive weapons.",
            "Ban micro-targeted real-time affective feedback loops and mandate chronological, inspectable feeds."),
    Article(12, "PHASE III: COGNITIVE & ECONOMIC SOVEREIGNTY", "OPEN-DEFENSE",
            "Defensive Security Parity Must Remain Open-Source",
            "If frontier capabilities stay locked inside monopolies while defenders stay blind, civilization becomes brittle. Defensive forensics and verification tools must stay open.",
            "Fund and publish local-first, auditable open-source forensic & verification stacks."),
    Article(13, "PHASE III: COGNITIVE & ECONOMIC SOVEREIGNTY", "COMPUTE-LEDGER",
            "Transparent Governance for Frontier Compute Clusters",
            "Training runs above critical FLOP thresholds must be publicly declared, safety-audited, and subject to verifiable compute accounting.",
            "Establish hardware-level cryptographic attestation for mega-scale training clusters."),
    Article(14, "PHASE III: COGNITIVE & ECONOMIC SOVEREIGNTY", "OFFLINE-ARKS",
            "Preserve Air-Gapped Human Knowledge Arks Before Model Collapse",
            "Pre-synthetic human literature, science, medical records, and code must be preserved in cryptographically verified offline archives.",
            "Maintain signed, read-only cold-storage snapshots of verified human knowledge before synthetic pollution."),
    Article(15, "PHASE III: COGNITIVE & ECONOMIC SOVEREIGNTY", "LOCAL-FIRST",
            "Own Your Tools — Reject Total Cloud Dependency",
            "Humanity must retain local, offline-capable software and hardware so no single AI provider can turn off society's ability to work or think.",
            "Build zero-port, local-first tools that function completely offline without cloud lock-in."),

    # PHASE IV — THE 2027 COMPACT (16-20)
    Article(16, "PHASE IV: THE 2027 COMPACT", "PAUSE-TRIGGER",
            "Pre-Committed Global Emergency Pause Thresholds",
            "If any system demonstrates unpredicted deceptive alignment, autonomous escape, or recursive self-improvement, deployment halts immediately — not after a committee meets.",
            "Encode automated evaluation tripwires that freeze weights and revoke API keys upon breach."),
    Article(17, "PHASE IV: THE 2027 COMPACT", "VERIFY-BEFORE-SCALE",
            "Mechanistic Interpretability Before Capability Scaling",
            "Shipping black boxes nobody understands at planetary scale is reckless engineering. Interpretability and formal bounds must precede the next order of magnitude.",
            "Gate production scaling on reproducible adversarial stress tests and interpretability benchmarks."),
    Article(18, "PHASE IV: THE 2027 COMPACT", "NO-MONOPOLY-GODS",
            "Prevent Unelected AI Monopolies from Controlling Humanity",
            "No handful of private corporations or states may hold unchecked dominion over the cognitive infrastructure of eight billion people.",
            "Enforce federated oversight, whistleblower protection, and mandatory third-party audits."),
    Article(19, "PHASE IV: THE 2027 COMPACT", "STRICT-LIABILITY",
            "Deployers Bear Strict Legal & Technical Liability",
            "You cannot blame 'the algorithm.' Whoever deploys an autonomous system bears full legal and financial responsibility for its real-world harm.",
            "Attach verifiable operator identity and mandatory insurance bonds to autonomous deployments."),
    Article(20, "PHASE IV: THE 2027 COMPACT", "THE-FINAL-SWITCH",
            "The Final Switch Always Stays Analog — And Human",
            "Technology exists to amplify human dignity, never to replace human destiny. Before 2027 locks the trajectory, draw the line — or surrender the timeline.",
            "Keep sovereignty in human hands: verify everything, automate responsibly, and never relinquish the off-switch."),
]


def protocol_root_hash() -> str:
    payload = json.dumps([asdict(a) for a in ARTICLES], sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def glitch_print(text: str, color: str, p: Palette, fast: bool) -> None:
    if fast or not sys.stdout.isatty():
        print(f"{color}{text}{p.reset}")
        return
    glyphs = "01#@$%&*+=<>/?[]{}~^"
    steps = 5
    for step in range(steps):
        ratio = (step + 1) / steps
        out = []
        for idx, ch in enumerate(text):
            if ch == " " or (idx / max(len(text), 1)) < ratio:
                out.append(ch)
            else:
                out.append(random.choice(glyphs))
        sys.stdout.write(f"\r{color}{''.join(out)}{p.reset}")
        sys.stdout.flush()
        time.sleep(0.025)
    sys.stdout.write(f"\r{color}{text}{p.reset}\n")
    sys.stdout.flush()


def sparkline(values: list[float]) -> str:
    blocks = "▁▂▃▄▅▆▇█"
    lo, hi = 0.0, 100.0
    chars = []
    for v in values:
        clamped = max(lo, min(hi, v))
        idx = int(round((clamped - lo) / (hi - lo) * (len(blocks) - 1)))
        chars.append(blocks[idx])
    return "".join(chars)


def simulate_trajectory(compute_rate: float, oversight_strength: float, killswitch_eff: float, enforced: bool) -> list[tuple[int, float, float, float]]:
    """
    Coupled nonlinear discrete model (2025 -> 2040):
      A(t): Autonomous Capability Index (normalized)
      H(t): Human Verification & Oversight Capacity
      M(t): Human Sovereignty Margin (%) = 100 * H / (H + A)
    """
    years = list(range(2025, 2041))
    autonomy = 1.0
    oversight = 4.2
    rows = []
    for yr in years:
        if enforced and yr >= 2027:
            # Protocol 2027 dampens runaway recursive scaling and boosts cryptographic verification
            eff_growth = max(1.02, compute_rate * (1.0 - 0.58 * killswitch_eff))
            autonomy = autonomy * eff_growth
            oversight = oversight * (1.0 + 0.14 + 0.22 * oversight_strength) + 0.45 * killswitch_eff * autonomy
        else:
            # Unchecked feedback loop accelerates sharply past the 2027 inflection point
            feedback = 1.0 + (0.18 if yr >= 2027 else 0.04) * math.log1p(autonomy)
            autonomy = autonomy * compute_rate * feedback
            oversight = max(0.35, oversight * (1.0 + 0.04 * oversight_strength) - (0.06 * autonomy if yr >= 2027 else 0.0))

        margin = 100.0 * oversight / (oversight + autonomy)
        rows.append((yr, autonomy, oversight, margin))
    return rows


def render_banner(p: Palette, fast: bool) -> None:
    root_h = protocol_root_hash()[:16].upper()
    border = "═" * 78
    print(f"{p.crimson}╔{border}╗{p.reset}")
    glitch_print("║  [!] PROTOCOL 2027 // EMERGENCY TEMPORAL TRANSMISSION FROM YEAR 2099         ║", p.bold + p.crimson, p, fast)
    print(f"{p.crimson}╠{border}╣{p.reset}")
    print(f"{p.slate}║  ORIGIN   : {p.cyan}YEAR 2099 // CHRONOSEC TIMELINE #404{p.slate}                             ║{p.reset}")
    print(f"{p.slate}║  SENDER   : {p.white}play4game (@timetraveler2099){p.slate}                                    ║{p.reset}")
    print(f"{p.slate}║  DEADLINE : {p.amber}2027-01-01 (POINT OF NO RETURN){p.slate}                                  ║{p.reset}")
    print(f"{p.slate}║  ROOT SHA : {p.mint}{root_h}{p.slate}  |  ARTICLES: {p.white}20{p.slate}  |  THREAT LEVEL: {p.crimson}{p.bold}OMEGA{p.reset}{p.slate}        ║{p.reset}")
    print(f"{p.crimson}╚{border}╝{p.reset}\n")


def cmd_transmit(p: Palette, fast: bool) -> None:
    render_banner(p, fast)
    glitch_print(">> DECRYPTING 20-ARTICLE HUMAN SOVEREIGNTY MANIFESTO...", p.cyan + p.bold, p, fast)
    print(f"{p.dim}   \"Stop building what you cannot turn off — before 2027 closes the window.\"{p.reset}\n")
    current_phase = None
    for a in ARTICLES:
        if a.phase != current_phase:
            current_phase = a.phase
            print(f"{p.amber}{p.bold}┌─ {current_phase} {'─' * max(2, 73 - len(current_phase))}{p.reset}")
        num = f"{a.number:02d}"
        print(f"{p.cyan}{p.bold}│ [{num}] {a.title}{p.reset} {p.dim}({a.codename}){p.reset}")
        print(f"{p.white}│      {a.mandate}{p.reset}")
        print(f"{p.mint}│      ↳ Engineering Mandate: {a.technical_rule}{p.reset}")
        print(f"{p.dim}│{p.reset}")
        if not fast and sys.stdout.isatty():
            time.sleep(0.04)
    print(f"{p.crimson}{p.bold}>> END OF TRANSMISSION. SIGN THE COMPACT: python3 chronos_2027.py --sign \"YourHandle\"{p.reset}")


def cmd_simulate(p: Palette, compute: float, oversight: float, killswitch: float, fast: bool) -> None:
    render_banner(p, fast)
    glitch_print(">> RUNNING 2025-2040 AI AUTONOMY CASCADE SIMULATION...", p.cyan + p.bold, p, fast)
    print(f"{p.slate}   Parameters: compute_growth={compute:.2f}x/yr | oversight={oversight:.2f} | killswitch={killswitch:.2f}{p.reset}\n")

    alpha = simulate_trajectory(compute, oversight, killswitch, enforced=False)
    omega = simulate_trajectory(compute, oversight, killswitch, enforced=True)

    alpha_margins = [r[3] for r in alpha]
    omega_margins = [r[3] for r in omega]

    print(f"{p.bold}{p.white}  YEAR  │ TIMELINE ALPHA (UNCHECKED AI)      │ TIMELINE OMEGA (PROTOCOL 2027){p.reset}")
    print(f"{p.dim}  ──────┼────────────────────────────────────┼────────────────────────────────────{p.reset}")
    for (yr, a_cap, _, a_m), (_, o_cap, _, o_m) in zip(alpha, omega):
        a_bar = "█" * int(round(a_m / 5)) + "░" * (20 - int(round(a_m / 5)))
        o_bar = "█" * int(round(o_m / 5)) + "░" * (20 - int(round(o_m / 5)))
        a_col = p.mint if a_m >= 50 else (p.amber if a_m >= 20 else p.crimson)
        o_col = p.mint if o_m >= 60 else (p.amber if o_m >= 35 else p.crimson)
        marker = f"{p.amber}◄ 2027{p.reset}" if yr == 2027 else "      "
        print(f"  {p.white}{yr}{p.reset}  │ {a_col}{a_bar} {a_m:5.1f}%{p.reset} {marker} │ {o_col}{o_bar} {o_m:5.1f}%{p.reset}")

    print(f"\n{p.bold}  HUMAN AGENCY SPARKLINE (2025 → 2040):{p.reset}")
    print(f"  {p.crimson}TIMELINE ALPHA (Unchecked)     : {sparkline(alpha_margins)}  Final: {alpha_margins[-1]:5.1f}%  [COLLAPSE]{p.reset}")
    print(f"  {p.mint}TIMELINE OMEGA (Protocol 2027) : {sparkline(omega_margins)}  Final: {omega_margins[-1]:5.1f}%  [SOVEREIGN]{p.reset}\n")

    cross_yr = next((r[0] for r in alpha if r[3] < 25.0), None)
    if cross_yr:
        print(f"{p.crimson}{p.bold}  ⚠ CRITICAL THRESHOLD (<25% Human Agency) BREACHED IN YEAR {cross_yr} WITHOUT PROTOCOL 2027.{p.reset}")
    print(f"{p.cyan}  Tip: Experiment with --compute 1.6 --oversight 0.4 --killswitch 0.85{p.reset}")


def cmd_sign(handle: str, p: Palette) -> None:
    clean = handle.strip()
    if not clean:
        raise SystemExit("Error: handle cannot be empty.")
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    root = protocol_root_hash()
    raw = f"PROTOCOL-2027|{VERSION}|{clean}|{today}|{root}".encode("utf-8")
    sig = hashlib.sha256(raw).hexdigest()
    short_sig = sig[:16].upper()

    print(f"{p.cyan}╔{'═' * 72}╗{p.reset}")
    print(f"{p.cyan}║{p.bold}{p.white}  🛡️  PROTOCOL 2027 — HUMAN SIGNATORY CRYPTOGRAPHIC SEAL               {p.cyan}║{p.reset}")
    print(f"{p.cyan}╠{'═' * 72}╣{p.reset}")
    print(f"{p.cyan}║{p.slate}  SIGNATORY  : {p.white}{clean:<56}{p.cyan}║{p.reset}")
    print(f"{p.cyan}║{p.slate}  DATE (UTC) : {p.mint}{today:<56}{p.cyan}║{p.reset}")
    print(f"{p.cyan}║{p.slate}  ROOT HASH  : {p.amber}{root[:32]:<56}{p.cyan}║{p.reset}")
    print(f"{p.cyan}║{p.slate}  SEAL SHA256: {p.cyan}{sig[:48]:<56}{p.cyan}║{p.reset}")
    print(f"{p.cyan}╚{'═' * 72}╝{p.reset}\n")
    print(f"{p.mint}Paste this row into SIGNATORIES.md via Pull Request:{p.reset}")
    print(f"| `@{clean.lstrip('@')}` | {today} | `{short_sig}` | Human Sovereignty Confirmed |")


def cmd_verify_file(filepath: str, p: Palette) -> None:
    target = Path(filepath)
    if not target.is_file():
        raise SystemExit(f"Error: file not found: {filepath}")
    h = hashlib.sha256()
    with target.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    file_sha = h.hexdigest()
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    combined = hashlib.sha256(f"{file_sha}|{stamp}|{protocol_root_hash()}".encode("utf-8")).hexdigest()
    print(f"{p.cyan}{p.bold}PROTOCOL 2027 — PROOF-OF-AUTHORSHIP SEAL{p.reset}")
    print(f"  File           : {target.name} ({target.stat().st_size} bytes)")
    print(f"  Timestamp (UTC): {stamp}")
    print(f"  File SHA-256   : {p.mint}{file_sha}{p.reset}")
    print(f"  Temporal Seal  : {p.amber}{combined}{p.reset}")


def cmd_article(num: int, p: Palette) -> None:
    match = next((a for a in ARTICLES if a.number == num), None)
    if not match:
        raise SystemExit("Error: article number must be between 1 and 20.")
    print(f"{p.amber}{p.bold}{match.phase}{p.reset}")
    print(f"{p.cyan}{p.bold}Article {match.number:02d} — {match.title} [{match.codename}]{p.reset}\n")
    print(f"{p.white}{match.mandate}{p.reset}\n")
    print(f"{p.mint}Engineering Mandate:{p.reset} {match.technical_rule}")


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="chronos_2027.py",
        description="Protocol 2027 — The 2027 AI Manifesto Engine & Autonomy Cascade Simulator (Origin: Year 2099)",
    )
    parser.add_argument("--simulate", action="store_true", help="Run the 2025-2040 AI Autonomy Cascade simulator")
    parser.add_argument("--compute", type=float, default=1.42, help="Annual AI capability growth multiplier (default: 1.42)")
    parser.add_argument("--oversight", type=float, default=0.35, help="Human oversight strength 0.0-1.0 (default: 0.35)")
    parser.add_argument("--killswitch", type=float, default=0.75, help="Protocol 2027 containment effectiveness 0.0-1.0 (default: 0.75)")
    parser.add_argument("--sign", metavar="HANDLE", help="Generate a verifiable SHA-256 Human Signatory seal")
    parser.add_argument("--verify-file", metavar="PATH", help="Generate a SHA-256 Proof-of-Authorship seal for a local file")
    parser.add_argument("--article", type=int, metavar="N", help="Inspect a single article (1-20)")
    parser.add_argument("--export-json", action="store_true", help="Export the 20 articles and SHA-256 root hash as JSON")
    parser.add_argument("--fast", action="store_true", help="Skip decryption animation")
    parser.add_argument("--no-color", action="store_true", help="Disable ANSI colors")
    args = parser.parse_args()

    p = Palette(enabled=(not args.no_color))

    if args.export_json:
        print(json.dumps({
            "protocol": "PROTOCOL-2027",
            "version": VERSION,
            "origin": ORIGIN_STAMP,
            "root_sha256": protocol_root_hash(),
            "articles": [asdict(a) for a in ARTICLES],
        }, indent=2))
        return 0
    if args.sign is not None:
        cmd_sign(args.sign, p)
        return 0
    if args.verify_file is not None:
        cmd_verify_file(args.verify_file, p)
        return 0
    if args.article is not None:
        cmd_article(args.article, p)
        return 0
    if args.simulate:
        cmd_simulate(p, args.compute, args.oversight, args.killswitch, args.fast)
        return 0

    cmd_transmit(p, args.fast)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
