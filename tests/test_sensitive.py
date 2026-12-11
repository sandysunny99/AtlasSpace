"""Name-based sensitivity rule (AS-16): flag private-looking names without flagging ordinary words."""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scanner"))
from scan_universe import is_sensitive  # noqa: E402


class Sensitive(unittest.TestCase):
    def test_flags_private_names(self):
        for n in ("bank statement.pdf", "BankStatement2024.pdf", "tax_2025.pdf", "W-2 form.pdf", "my SSN.png", "EAD card.jpg",
                  "visas.pdf", "passport scan.jpg", "id_rsa", "payslip-march.pdf", "1099-int.pdf"):
            self.assertTrue(is_sensitive(n, os.path.splitext(n)[1].lower().lstrip(".")), n)

    def test_ignores_ordinary_words(self):
        for n in ("README.md", "syntax.txt", "readme-first.txt", "breadcrumbs.js", "taxonomy.md", "bankruptcy-novel.epub", "lead.txt"):
            self.assertFalse(is_sensitive(n, os.path.splitext(n)[1].lower().lstrip(".")), n)


if __name__ == "__main__":
    unittest.main()
