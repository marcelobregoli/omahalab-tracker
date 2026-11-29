import unittest
from om_tracker.parser import parse_file

# Synthetic parser fixture only; not represented as a real ACR export.
SAMPLE = """Hand #123456 - PLO5 (Pot Limit Omaha 5 Card) - $0.05/$0.10 - 2026/11/23 12:00:00 UTC
Table TestTable 6-max Seat #1 is the button
Seat 1: Alice ($10.00)
Seat 2: Bob ($10.00)
Alice: posts small blind $0.05
Bob: posts big blind $0.10
*** HOLE CARDS ***
Alice: raises $0.20 to $0.30
Bob: calls $0.20
*** FLOP *** [As Kd 7c]
Alice: checks
Bob: bets $0.50
*** TURN *** [As Kd 7c] [2h]
*** RIVER *** [As Kd 7c 2h] [9s]
"""

class ParserTests(unittest.TestCase):
    def test_split_and_id(self):
        hands = parse_file(SAMPLE + "\n" + SAMPLE.replace("123456", "123457"))
        self.assertEqual(len(hands), 2)
        self.assertEqual(hands[0].hand_id, "123456")

    def test_plo5_and_records(self):
        hand = parse_file(SAMPLE)[0]
        self.assertEqual(hand.variant, "PLO5")
        self.assertEqual(len(hand.players), 2)
        self.assertGreaterEqual(len(hand.actions), 4)
        self.assertEqual(hand.board, ["As", "Kd", "7c", "2h", "9s"])

    def test_unknown_is_not_assumed_plo5(self):
        hand = parse_file("Hand #7 - Omaha - unknown format")[0]
        self.assertEqual(hand.variant, "unknown")
        self.assertTrue(hand.parse_warnings)

if __name__ == "__main__":
    unittest.main()
