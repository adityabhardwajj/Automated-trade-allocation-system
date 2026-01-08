# Automated Trade Allocation System

## Overview
This system automates the allocation of trades to employees based on their skills, roles, availability, and current workload. It replaces manual assignment to improve efficiency, reduce errors, and provide scalability.

## Business Rules and Logic
- **Eligibility**: Trades are assigned only to employees who are available, have the matching role, and are trained on the required template.
- **Load Balancing**: Among eligible employees, the one with the lowest current workload is selected.
- **Role Segregation**: Assignments respect role requirements (Maker1, Maker2, Checker).
- **Exception Handling**: Trades with no eligible employees are flagged for manager review.
- **Audit Trail**: All assignments are logged with timestamps.

## System Architecture
- **Trade Intake**: Reads trades from `trade_allocation.xlsx` (columns: Trade_ID, Template, Role, Status).
- **Employee Registry**: Reads employee data from `employees.xlsx` (columns: id, name, role, templates (comma-separated), available (bool), load (int)).
- **Allocation Engine**: Python script that processes trades and assigns them.
- **Dashboard**: Flask web app for manager visibility.
- **Output**: Updated trades saved to `allocated_trades.xlsx`.
- **Logging**: Audit log in `allocation_audit.log`.

## Deployment and Usage Guide
1. Ensure Python 3.x and virtual environment activated.
2. Install dependencies: `pip install pandas openpyxl flask`
3. Prepare input files: `trade_allocation.xlsx` and `employees.xlsx` with sample data.
4. Run: `python trade_allocator.py`
5. Access dashboard at http://127.0.0.1:5000/

## Sample Test Data
- Trades: See `trade_allocation.xlsx` (20 sample trades with random templates and roles).
- Employees: See `employees.xlsx` (10 sample employees with random roles, templates, availability, and load).
- Validation: Run script and check dashboard for assignments and exceptions.

## Validation Report
- Tested with 20 trades and 10 employees across 10 templates.
- Assignments based on eligibility (role, template, availability) and load balancing.
- Exceptions for trades with no eligible employees.
- Dashboard displays correct counts and details.