import unittest
from pathlib import Path


class PredictionRefreshTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1]
        self.app = root.joinpath('assets', 'js', 'app.js').read_text(encoding='utf-8')
        self.html = root.joinpath('index.html').read_text(encoding='utf-8')
        self.css = root.joinpath('assets', 'css', 'style.css').read_text(encoding='utf-8')
        self.refresh = self.app.split("refreshPredictionButton.addEventListener('click'", 1)[1].split(
            'const chart =', 1
        )[0]

    def test_refresh_is_read_only_uncached_and_reports_success_or_failure(self):
        self.assertIn('if (predictionRefreshInProgress) return;', self.refresh)
        self.assertIn('refreshPredictionButton.disabled = true;', self.refresh)
        self.assertIn("await loadSupabaseTransactions()", self.refresh)
        self.assertIn('else updateSummary();', self.refresh)
        self.assertNotIn("method: 'POST'", self.refresh)
        self.assertNotIn("supabaseRequest('jarvis-action'", self.refresh)
        self.assertIn("showToast('Prediction updated.');", self.refresh)
        self.assertIn("showToast('Could not refresh the prediction. Please try again.', true);", self.refresh)
        self.assertIn("cache: 'no-store'", self.app)
        self.assertIn("/rest\\/v1\\/(transactions|financial_profile)$/", self.app)
        self.assertIn('transactions = result.transactions;', self.app)
        self.assertIn('monthEndForecast = result.month_end_forecast;', self.app)
        self.assertIn('updateSummary();', self.app)

    def test_transaction_added_copy_is_only_used_after_transaction_form_save(self):
        self.assertNotIn('Transaction added successfully.</div>', self.html)
        self.assertEqual(self.app.count('Transaction added successfully.'), 1)
        self.assertIn("showToast('Signed in successfully.');", self.app)
        self.assertIn("showToast('Transaction deleted.');", self.app)
        self.assertIn("showToast('Budget updated.');", self.app)

    def test_toast_is_polite_dismissible_and_clear_of_jarvis_and_modals(self):
        toast = self.html.split('id="liveToast"', 1)[1].split('</div></div>', 1)[0]
        self.assertIn('role="status"', toast)
        self.assertIn('aria-live="polite"', toast)
        self.assertIn('data-bs-autohide="true"', toast)
        self.assertIn('data-bs-delay="5000"', toast)
        self.assertIn('data-bs-dismiss="toast"', toast)
        self.assertIn('aria-label="Close notification"', toast)
        self.assertIn('bottom:92px;', self.css)
        self.assertIn('z-index:990;', self.css)
        self.assertIn('.jarvis-chat-widget { position:fixed; right:22px; bottom:24px; z-index:1000;', self.css)

    def test_money_fonts_and_budget_ring_follow_displayed_percentage(self):
        self.assertIn("amount.className = `amount money-amount", self.app)
        self.assertIn('font-family:Inter,system-ui,sans-serif;', self.css)
        self.assertIn('font-variant-numeric:tabular-nums;', self.css)
        self.assertIn("budgetRing.style.setProperty('--budget-ring-progress', `${Math.min(100, Math.max(0, roundedPercent))}%`);", self.app)
        self.assertIn('background:conic-gradient(var(--budget-ring-color,#93bb4a) 0% var(--budget-ring-progress),#e3f3bc var(--budget-ring-progress) 100%);', self.css)


if __name__ == '__main__':
    unittest.main()
