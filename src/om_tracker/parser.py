"""Conservative WPN text hand-history segmentation and PLO5 detection.

This module deliberately preserves raw text and avoids inventing financial
semantics until real WPN PLO5 samples have been validated.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
import hashlib
import re

HAND_START = re.compile(r"(?im)^Hand\s+#(?P<id>[A-Za-z0-9_-]+)\b.*$")
PLO5_HINTS = re.compile(r"(?i)(\bPLO5\b|5[- ]Card\s+Omaha|Five[- ]Card\s+Omaha|Omaha\s*\(Pot Limit\)\s*[-—:]?.*\b5\s*cards\b)")
PLO4_HINTS = re.compile(r"(?i)(\bPLO4\b|4[- ]Card\s+Omaha|Four[- ]Card\s+Omaha)")
CARD = r"(?:[2-9TJQKA][cdhs])"

@dataclass
class ParsedHand:
    hand_id: str
    game_label: str
    variant: str
    table_name: str | None
    timestamp_text: str | None
    players: list[dict]
    actions: list[dict]
    board: list[str]
    hero_cards: list[str]
    raw_text: str
    raw_sha256: str
    parse_warnings: list[str]

    def to_dict(self):
        return asdict(self)


def split_hands(text: str) -> list[str]:
    matches = list(HAND_START.finditer(text))
    return [text[m.start():matches[i + 1].start() if i + 1 < len(matches) else len(text)].strip()
            for i, m in enumerate(matches)]


def parse_hand(raw: str) -> ParsedHand:
    lines = [line.rstrip() for line in raw.splitlines() if line.strip()]
    header = lines[0] if lines else ""
    m = HAND_START.match(header)
    hand_id = m.group("id") if m else "unknown-" + hashlib.sha256(raw.encode()).hexdigest()[:16]
    variant = "PLO5" if PLO5_HINTS.search(header) else ("PLO4" if PLO4_HINTS.search(header) else "unknown")
    warnings: list[str] = []
    if variant == "unknown": warnings.append("Game variant not explicit in header; excluded from PLO5 aggregates")
    table_match = re.search(r"(?im)^Table\s+(.+?)(?:\s+\d+[- ]max)?\s*$", raw)
    date_match = re.search(r"\b(20\d{2}[/-]\d{2}[/-]\d{2}[^\r\n]*)", header)
    players = []
    for line in lines:
        seat = re.match(r"(?i)^Seat\s+(\d+)\s*:\s*(.+?)\s+\(([-$€£\d., ]+)\)", line)
        if seat:
            players.append({"seat": int(seat.group(1)), "name": seat.group(2).strip(), "stack_text": seat.group(3).strip()})
    actions = []
    for line in lines:
        am = re.match(r"^(.+?):\s+(folds|checks|calls|bets|raises|posts\s+.+?)(?:\s+(.+))?$", line, re.I)
        if am:
            actions.append({"player": am.group(1).strip(), "action": am.group(2).lower(), "amount_text": (am.group(3) or "").strip(), "raw": line})
    board = []
    for street in ("FLOP", "TURN", "RIVER"):
        bm = re.search(rf"(?im)^\*{{3}}\s*{street}\s*\*{{3}}(.*)$", raw)
        if bm:
            groups = re.findall(r"\[([^]]+)\]", bm.group(1))
            if groups:
                board.extend(re.findall(CARD, groups[-1]))
    hero_cards = []
    for pat in (r"(?im)^Dealt to (?:Hero|You|\S+)\s+\[([^]]+)\]", r"(?im)^\S+\s+shows\s+\[([^]]+)\]"):
        cm = re.search(pat, raw)
        if cm:
            hero_cards = re.findall(CARD, cm.group(1))
            if hero_cards: break
    if variant == "PLO5" and hero_cards and len(hero_cards) != 5:
        warnings.append(f"PLO5 header but captured {len(hero_cards)} hole cards")
    if not players: warnings.append("No seat/player records recognized")
    if not actions: warnings.append("No betting actions recognized")
    return ParsedHand(hand_id, header, variant, table_match.group(1).strip() if table_match else None,
                      date_match.group(1).strip() if date_match else None, players, actions, board,
                      hero_cards, raw, hashlib.sha256(raw.encode()).hexdigest(), warnings)


def parse_file(text: str) -> list[ParsedHand]:
    return [parse_hand(block) for block in split_hands(text)]
