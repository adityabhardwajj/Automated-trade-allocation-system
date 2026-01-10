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

from flask import Flask, render_template, request, jsonify
import os

app = Flask(__name__, template_folder='templates')

def get_eligible_employees_for_trade(trade):
    return [emp for emp in employees if emp['available'] and emp['role'] == trade['Role'] and trade['Template'] in emp['templates']]

@app.route('/')
def dashboard():
    total_trades = len(trades)
    assigned = sum(1 for t in trades if t['Status'] == 'Assigned')
    exceptions = sum(1 for t in trades if t['Status'] == 'Exception')
    employee_names = [emp['name'] for emp in employees]
    employee_loads = [emp['load'] for emp in employees]
    return render_template('dashboard.html', 
                         total_trades=total_trades, 
                         assigned=assigned, 
                         exceptions=exceptions,
                         employee_names=employee_names,
                         employee_loads=employee_loads)

@app.route('/trades')
def view_trades():
    return render_template('trades.html', trades=trades)

@app.route('/employees')
def view_employees():
    return render_template('employees.html', employees=employees)

@app.route('/exceptions')
def view_exceptions():
    exceptions_list = [t for t in trades if t['Status'] == 'Exception']
    eligible_employees = {t['Trade_ID']: get_eligible_employees_for_trade(t) for t in exceptions_list}
    return render_template('exceptions.html', exceptions=exceptions_list, eligible_employees=eligible_employees)

@app.route('/api/activity')
def get_activity():
    activities = []
    if os.path.exists('allocation_audit.log'):
        with open('allocation_audit.log', 'r') as f:
            lines = f.readlines()[-10:]  # Last 10 activities
            activities = [line.strip() for line in lines]
    return jsonify({'activities': activities})

@app.route('/api/assign', methods=['POST'])
def assign_trade():
    data = request.get_json()
    trade_id = data['trade_id']
    emp_id = data['emp_id']
    
    trade = next((t for t in trades if t['Trade_ID'] == trade_id), None)
    emp = next((e for e in employees if e['id'] == emp_id), None)
    
    if trade and emp and trade['Status'] == 'Exception':
        trade['Status'] = 'Assigned'
        trade['Assigned_Employee'] = emp_id
        emp['load'] += 1
        logging.info(f"Trade {trade_id} manually assigned to Employee {emp_id} ({emp['name']})")
        # Update the Excel file
        df = pd.DataFrame(trades)
        df.to_excel('allocated_trades.xlsx', index=False)
        return jsonify({'success': True})
    return jsonify({'success': False})

if __name__ == "__main__":
    allocate_trades()
    generate_dashboard()
    save_results()
    print("Starting dashboard on http://127.0.0.1:5000/")
    app.run(debug=True)
    app.run(debug=True)