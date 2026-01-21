from flask import request, jsonify, session
from . import auth_bp
from backend.models import db, Employee


@auth_bp.route('/login', methods=['POST'])
def login():
    """Employee login by selecting identity"""
    data = request.get_json()
    employee_id = data.get('employee_id')

    if not employee_id:
        return jsonify({'error': 'Employee ID is required'}), 400

    employee = Employee.query.get(employee_id)
    if not employee:
        return jsonify({'error': 'Employee not found'}), 404

    if not employee.is_active:
        return jsonify({'error': 'Employee is not active'}), 403

    # Store in session
    session['employee_id'] = employee.id
    session['employee_role'] = employee.role

    return jsonify({
        'message': 'Login successful',
        'employee': employee.to_dict()
    })


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Employee logout"""
    session.clear()
    return jsonify({'message': 'Logout successful'})


@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    """Get current logged in user"""
    employee_id = session.get('employee_id')
    if not employee_id:
        return jsonify({'error': 'Not logged in'}), 401

    employee = Employee.query.get(employee_id)
    if not employee:
        return jsonify({'error': 'Employee not found'}), 404

    return jsonify({'employee': employee.to_dict()})


@auth_bp.route('/employees', methods=['GET'])
def get_login_employees():
    """Get list of active employees for login selection"""
    employees = Employee.query.filter_by(is_active=True).all()
    return jsonify({
        'employees': [e.to_dict() for e in employees]
    })
