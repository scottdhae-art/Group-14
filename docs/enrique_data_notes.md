
# EIDO AI CUSTOMER ASSISTANT

## Enrique Ennis – Data & Sample Bill Developer

### 1. Role and Responsibilities

My responsibility in the EIDO AI Customer Assistant project is to develop the electricity bill calculator and prepare electricity billing data for the application.

### 2. Bill Calculator

I developed the Python bill calculator in modules/bill_calculator.py.

The calculator uses:
- Energy rate
- Fuel rate
- Service charge
- Fixed adjustment
- Tax rate

It calculates the subtotal, tax and final electricity bill.

### 3. Electricity Bill Data

I prepared an electricity bill record containing:
- Customer name
- Account number
- Billing period
- Meter readings
- Electricity consumption
- Charges and taxes
- Total amount due

### 4. Monthly Usage Data

I prepared six months of electricity consumption records for Enrique Ennis.

The records can help the EIDO assistant answer questions about previous electricity usage.

### 5. Tariff Assumptions

The project uses fictional demonstration rates:

- Energy: JMD $20.00 per kWh
- Fuel: JMD $8.00 per kWh
- Service charge: JMD $600.00
- Fixed adjustment: JMD $250.00
- Tax: 15%

These rates are for project testing and are not official JPS tariff rates.

### 6. Testing and Verification

I tested the bill calculator using 250 kWh.

The calculated total was JMD $9,027.50.

The test was successful, and the calculated charges matched the expected results.

### 7. Project Files

- modules/bill_calculator.py
- data/demo/sample_jps_bill.json
- data/demo/sample_usage_data.csv
- data/demo/tariff_assumptions.txt

### 8. Conclusion

My contribution provides the EIDO AI Customer Assistant with electricity billing calculations, customer bill information, tariff assumptions and historical electricity usage data.
