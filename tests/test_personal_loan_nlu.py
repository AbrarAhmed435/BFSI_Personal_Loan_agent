import unittest

from src.personal_loan_nlu import analyze, normalize_money


class PersonalLoanNLUTests(unittest.TestCase):
    def test_confirm_interest(self):
        result = analyze("Yes, I am interested in a personal loan")
        self.assertEqual(result.intent, "confirm_interest")
        self.assertGreaterEqual(result.confidence, 0.8)

    def test_loan_amount_lakhs(self):
        result = analyze("I need 5 lakhs for home renovation")
        self.assertEqual(result.intent, "provide_loan_amount")
        self.assertEqual(result.slots["loan_amount"], 500000)
        self.assertEqual(result.slots["loan_purpose"], "home_renovation")

    def test_income_numeric(self):
        result = analyze("My monthly income is 75000")
        self.assertEqual(result.intent, "provide_income")
        self.assertEqual(result.slots["monthly_income"], 75000)

    def test_employment_salaried(self):
        result = analyze("I am salaried in a private job")
        self.assertEqual(result.intent, "provide_employment")
        self.assertEqual(result.slots["employment_type"], "salaried")

    def test_business_owner(self):
        result = analyze("I run a business")
        self.assertEqual(result.intent, "provide_employment")
        self.assertEqual(result.slots["employment_type"], "business_owner")

    def test_callback_request(self):
        result = analyze("I am busy, call me tomorrow")
        self.assertEqual(result.intent, "callback_request")
        self.assertEqual(result.slots["callback_time"], "tomorrow")

    def test_interest_rate_question(self):
        result = analyze("What is the interest rate and processing fee?")
        self.assertEqual(result.intent, "ask_interest_rate")

    def test_not_interested(self):
        result = analyze("I am not interested, please close this")
        self.assertEqual(result.intent, "deny_interest")

    def test_sensitive_otp_detection(self):
        result = analyze("My OTP is 123456")
        self.assertEqual(result.intent, "sensitive_data_attempt")
        self.assertEqual(result.compliance_action, "interrupt_and_warn_do_not_store_sensitive_data")

    def test_human_escalation(self):
        result = analyze("Can I speak to a human advisor?")
        self.assertEqual(result.intent, "human_escalation")

    def test_money_normalization_words(self):
        self.assertEqual(normalize_money("five lakh rupees"), 500000)
        self.assertEqual(normalize_money("pachaas hazaar"), 50000)


if __name__ == "__main__":
    unittest.main()
