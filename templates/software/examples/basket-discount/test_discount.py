import unittest

from discount import allocate


class DiscountTest(unittest.TestCase):
    def test_equal_shares_use_sku_as_tiebreaker(self):
        prices = {"C": 100, "A": 100, "B": 100}
        shares = allocate(prices, 100)
        self.assertEqual(sum(shares.values()), 100, "discount conservation regression")
        self.assertEqual(shares, {"A": 34, "B": 33, "C": 33})
        self.assertEqual(sum(price - shares[sku] for sku, price in prices.items()), 200)

    def test_larger_remainder_wins_before_sku_order(self):
        self.assertEqual(allocate({"A": 100, "B": 200}, 1), {"A": 0, "B": 1})

    def test_zero_discount(self):
        self.assertEqual(allocate({"A": 99, "B": 1}, 0), {"A": 0, "B": 0})

    def test_full_discount(self):
        self.assertEqual(allocate({"A": 99, "B": 1}, 100), {"A": 99, "B": 1})

    def test_reject_invalid_input(self):
        for prices, discount in [({}, 0), ({"A": 0}, 0), ({"A": -1}, 0),
                                 ({"A": 100}, -1), ({"A": 100}, 101),
                                 ({"A": 2.5}, 1), ({"A": 100}, 1.5)]:
            with self.subTest(prices=prices, discount=discount):
                with self.assertRaises(ValueError):
                    allocate(prices, discount)


if __name__ == "__main__":
    unittest.main()
