from datetime import date, timedelta

from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestKhLeaveBalance(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.employee = cls.env["hr.employee"].create({"name": "Balance Test Employee"})
        cls.annual = cls.env["hr.leave.type"].create({
            "name": "Balance Test Annual",
            "requires_allocation": True,
            "request_unit": "day",
        })
        cls.free = cls.env["hr.leave.type"].create({"name": "Balance Test Unpaid", "requires_allocation": False})
        today = date.today()
        allocation = cls.env["hr.leave.allocation"].create({
            "name": "Annual",
            "employee_id": cls.employee.id,
            "holiday_status_id": cls.annual.id,
            "number_of_days": 20,
            "date_from": today - timedelta(days=60),
            "date_to": today + timedelta(days=300),
        })
        allocation.action_approve()
        cls.monday = today + timedelta(days=7 - today.weekday())  # next Monday

    def request(self, leave_type, start, days):
        return self.env["hr.leave"].create({
            "employee_id": self.employee.id,
            "holiday_status_id": leave_type.id,
            "request_date_from": start,
            "request_date_to": start + timedelta(days=days - 1),
        })

    def test_balance_before_and_after_the_request(self):
        first = self.request(self.annual, self.monday, 3)
        self.assertTrue(first.kh_balance_show)
        self.assertEqual((first.kh_balance_before, first.kh_balance_after), (20, 17))
        self.assertEqual(first.kh_balance_unit, "days")

        # A second request sees the first one taken from the balance.
        second = self.request(self.annual, self.monday + timedelta(days=7), 2)
        self.assertEqual((second.kh_balance_before, second.kh_balance_after), (17, 15))

        # The first one now counts the second (pending) as booked, and
        # approving it doesn't change what it shows.
        first.invalidate_recordset()
        self.assertEqual((first.kh_balance_before, first.kh_balance_after), (18, 15))
        first.action_approve()
        first.invalidate_recordset()
        self.assertEqual((first.kh_balance_before, first.kh_balance_after), (18, 15))

    def test_no_balance_without_allocations(self):
        leave = self.request(self.free, self.monday, 1)
        self.assertFalse(leave.kh_balance_show)
