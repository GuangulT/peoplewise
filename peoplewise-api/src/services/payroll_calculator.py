from decimal import Decimal, ROUND_HALF_UP
from typing import List, Dict, Any, Tuple

# Assuming SalaryRead, SalaryAllowanceRead, SalaryDeductionRead schemas are available
# For type hinting. If they cause circular dependencies, use 'Any' or forward refs.
from src.schemas.payroll import (
    SalaryRead,
    SalaryAllowanceRead,
    SalaryDeductionRead,
    PayslipAllowanceEntryRead,
    PayslipDeductionEntryRead,
)
from src.models.employee import (
    Employee,
)  # For type hinting, not strictly needed for mock calc


class PayrollCalculator:
    def _calculate_individual_deduction(
        self, base_salary: Decimal, deduction: SalaryDeductionRead
    ) -> Decimal:
        """Calculates a single deduction amount."""
        if deduction.is_percentage:
            # Assuming deduction.amount is stored as percentage value e.g. 20 for 20%
            return (base_salary * (deduction.amount / Decimal(100))).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
        return deduction.amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def calculate_employee_payslip_data(
        self,
        # employee: Employee, # The ORM employee model, useful for fetching historical data or complex rules
        current_salary: SalaryRead,  # Current salary details from Pydantic schema
        month: int,  # For context, e.g., if some deductions/allowances are month-specific
        year: int,  # For context
    ) -> Dict[str, Any]:
        """
        MOCK: Calculates payslip components based on the current salary data.
        Returns a dictionary with data needed to create a Payslip ORM object and its entries.
        """

        base_salary_decimal = (
            current_salary.base_salary
        )  # Already Decimal from SalaryRead

        # Calculate total allowances
        total_allowances = Decimal(0)
        payslip_allowances: List[Dict[str, Any]] = []
        for allowance in current_salary.allowances:
            total_allowances += allowance.amount
            payslip_allowances.append(
                {
                    "allowance_type": allowance.allowance_type,
                    "amount": allowance.amount.quantize(
                        Decimal("0.01"), rounding=ROUND_HALF_UP
                    ),
                }
            )
        total_allowances = total_allowances.quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

        # Calculate gross pay
        gross_pay = (base_salary_decimal + total_allowances).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

        # Calculate total deductions
        total_deductions = Decimal(0)
        payslip_deductions: List[Dict[str, Any]] = []
        for deduction in current_salary.deductions:
            calculated_ded_amount = self._calculate_individual_deduction(
                base_salary_decimal, deduction
            )
            total_deductions += calculated_ded_amount
            payslip_deductions.append(
                {
                    "deduction_type": deduction.deduction_type,
                    "amount": calculated_ded_amount,
                }
            )
        total_deductions = total_deductions.quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

        # Calculate net pay
        net_pay = (gross_pay - total_deductions).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

        # This data will be used to create Payslip, PayslipAllowanceEntry, PayslipDeductionEntry ORM objects.
        return {
            "base_salary": base_salary_decimal,
            "gross_pay": gross_pay,
            "total_allowances": total_allowances,
            "total_deductions": total_deductions,
            "net_pay": net_pay,
            "allowance_entries_data": payslip_allowances,  # Data for PayslipAllowanceEntry models
            "deduction_entries_data": payslip_deductions,  # Data for PayslipDeductionEntry models
            # Other fields like employee_id, month, year, pay_date will be added by the caller (task)
        }


# Example usage (conceptual):
# if __name__ == '__main__':
#     calc = PayrollCalculator()
#     mock_salary_read = SalaryRead( # Simplified for example
#         id=1, employee_id=1, base_salary=Decimal("5000.00"), currency="USD",
#         pay_frequency=PayFrequencyEnum.MONTHLY, effective_date=date(2024,1,1), is_current=True,
#         created_at=datetime.now(), updated_at=datetime.now(),
#         allowances=[
#             SalaryAllowanceRead(id=1, allowance_type="Bonus", amount=Decimal("500.00"), description="Performance bonus")
#         ],
#         deductions=[
#             SalaryDeductionRead(id=1, deduction_type="Tax", amount=Decimal("20"), is_percentage=True, description="Income Tax"),
#             SalaryDeductionRead(id=2, deduction_type="Insurance", amount=Decimal("150.00"), is_percentage=False, description="Health Insurance")
#         ]
#         # net_salary will be calculated by _populate_salary_read in service for SalaryRead normally
#     )
#     payslip_data = calc.calculate_employee_payslip_data(mock_salary_read, month=1, year=2024)
#     print(payslip_data)
#     # Expected: base=5000, total_allowances=500, gross=5500
#     # Deductions: Tax = 5000 * 0.20 = 1000. Insurance = 150. Total_deductions = 1150.
#     # Net_pay = 5500 - 1150 = 4350.
#     # allowance_entries_data: [{'allowance_type': 'Bonus', 'amount': Decimal('500.00')}]
#     # deduction_entries_data: [{'deduction_type': 'Tax', 'amount': Decimal('1000.00')}, {'deduction_type': 'Insurance', 'amount': Decimal('150.00')}]
