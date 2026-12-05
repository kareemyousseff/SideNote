import unittest

from sidenote import function_names, missing_functions

SOURCE = """
function totalOnPage(page) {}
function sumFailure(invoice) {}
export async function extractInvoice(page) {
  async function callModel(contents) {}
  async function fill(state) {}
  function check(state) {}
  function next(state) {}
}
export function readInvoices(file) {}
def field_report(before):
    pass
"""


class ExplanationCoverageTest(unittest.TestCase):
    def test_lists_every_function_in_the_file(self):
        self.assertEqual(
            function_names(SOURCE),
            [
                "totalOnPage",
                "sumFailure",
                "extractInvoice",
                "callModel",
                "fill",
                "check",
                "next",
                "readInvoices",
                "field_report",
            ],
        )

    def test_reports_a_function_the_explanation_leaves_out(self):
        explanation = (
            "`totalOnPage(page)` reads the total. `sumFailure(invoice)` compares. "
            "`extractInvoice(page)` reads the bill. `readInvoices(file)` opens the file. "
            "`field_report()` scores the change. To check the saved list."
        )
        self.assertEqual(
            missing_functions(SOURCE, explanation),
            ["callModel", "fill", "check", "next"],
        )

    def test_passes_when_every_function_name_is_present(self):
        explanation = " ".join(f"`{name}`" for name in function_names(SOURCE))
        self.assertEqual(missing_functions(SOURCE, explanation), [])


if __name__ == "__main__":
    unittest.main()
