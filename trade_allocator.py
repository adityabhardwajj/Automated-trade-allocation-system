import pandas as pd
import logging
from datetime import datetime
import random

logging.basicConfig(filename='allocation_audit.log', level=logging.INFO,
                    format='%(asctime)s - %(message)s')

try:
    emp_df = pd.read_excel('employees.xlsx', engine='openpyxl')
    employees = emp_df.to_dict('records')
    for emp in employees:
        emp['templates'] = emp['templates'].split(',')
except Exception as e:
    print(f"Error reading employees Excel: {e}")
    employees = []

if not employees:
    print("No employees loaded. Please ensure 'employees.xlsx' exists and is properly formatted.")
    exit(1)

try:
    trades_df = pd.read_excel('trade_allocation.xlsx', engine='openpyxl')
    trades = trades_df.to_dict('records')
    for trade in trades:
        trade['Assigned_Employee'] = None
except Exception as e:
    print(f"Error reading trades Excel: {e}")
    trades = []

if not trades:
    print("No trades loaded. Please ensure 'trade_allocation.xlsx' exists and is properly formatted.")
    exit(1)

def allocate_trades():
    for trade in trades:
        if trade['Status'] != 'Pending':
            continue
        eligible = [emp for emp in employees if emp['available'] and emp['role'] == trade['Role'] and trade['Template'] in emp['templates']]
        if eligible:
            assigned = min(eligible, key=lambda x: x['load'])
            trade['Status'] = 'Assigned'
            trade['Assigned_Employee'] = assigned['id']
            assigned['load'] += 1
            logging.info(f"Trade {trade['Trade_ID']} assigned to Employee {assigned['id']} ({assigned['name']})")
        else:
            trade['Status'] = 'Exception'
            logging.warning(f"No eligible employee for Trade {trade['Trade_ID']} (Template: {trade['Template']}, Role: {trade['Role']})")

def generate_dashboard():
    total_trades = len(trades)
    assigned = sum(1 for t in trades if t['Status'] == 'Assigned')
    exceptions = sum(1 for t in trades if t['Status'] == 'Exception')
    print("=== Manager Dashboard ===")
    print(f"Total Trades: {total_trades}")
    print(f"Assigned: {assigned}")
    print(f"Exceptions: {exceptions}")
    print("\nEmployee Workload:")
    for emp in employees:
        print(f"{emp['name']} ({emp['role']}): {emp['load']} active trades")
    print("\nException Queue:")
    for t in trades:
        if t['Status'] == 'Exception':
            print(f"Trade {t['Trade_ID']}: {t['Template']} - {t['Role']}")

def save_results():
    df = pd.DataFrame(trades)
    df.to_excel('allocated_trades.xlsx', index=False)
    print("Results saved to allocated_trades.xlsx")

from flask import Flask, render_template_string

app = Flask(__name__)

@app.route('/')
def dashboard():
    total_trades = len(trades)
    assigned = sum(1 for t in trades if t['Status'] == 'Assigned')
    exceptions = sum(1 for t in trades if t['Status'] == 'Exception')
    html = f"""
    <h1>Manager Dashboard</h1>
    <p>Total Trades: {total_trades}</p>
    <p>Assigned: {assigned}</p>
    <p>Exceptions: {exceptions}</p>
    <h2>Employee Workload</h2>
    <ul>
    {"".join(f"<li>{emp['name']} ({emp['role']}): {emp['load']} active trades</li>" for emp in employees)}
    </ul>
    <h2>Exception Queue</h2>
    <ul>
    {"".join(f"<li>Trade {t['Trade_ID']}: {t['Template']} - {t['Role']}</li>" for t in trades if t['Status'] == 'Exception')}
    </ul>
    """
    return render_template_string(html)

if __name__ == "__main__":
    allocate_trades()
    generate_dashboard()
    save_results()
    print("Starting dashboard on http://127.0.0.1:5000/")
    app.run(debug=True)