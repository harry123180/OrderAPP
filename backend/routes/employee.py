from flask import request, jsonify, session
from datetime import datetime, date
from sqlalchemy import extract
from . import employee_bp
from backend.models import db, Employee, Attendance, Schedule


@employee_bp.route('/clock-in', methods=['POST'])
def clock_in():
    """Clock in for the current employee"""
    employee_id = session.get('employee_id')
    if not employee_id:
        return jsonify({'error': 'Not logged in'}), 401

    today = date.today()

    # Check if already clocked in today
    existing = Attendance.query.filter_by(
        employee_id=employee_id,
        date=today
    ).first()

    if existing and existing.clock_in and not existing.clock_out:
        return jsonify({'error': 'Already clocked in'}), 400

    if existing and existing.clock_out:
        return jsonify({'error': 'Already completed shift for today'}), 400

    # Create new attendance record
    attendance = Attendance(
        employee_id=employee_id,
        date=today,
        clock_in=datetime.now()
    )

    db.session.add(attendance)
    db.session.commit()

    return jsonify({
        'message': 'Clocked in successfully',
        'attendance': attendance.to_dict()
    })


@employee_bp.route('/clock-out', methods=['POST'])
def clock_out():
    """Clock out for the current employee"""
    employee_id = session.get('employee_id')
    if not employee_id:
        return jsonify({'error': 'Not logged in'}), 401

    today = date.today()

    # Find today's attendance record
    attendance = Attendance.query.filter_by(
        employee_id=employee_id,
        date=today
    ).first()

    if not attendance:
        return jsonify({'error': 'No clock-in record found for today'}), 400

    if attendance.clock_out:
        return jsonify({'error': 'Already clocked out'}), 400

    attendance.clock_out = datetime.now()
    db.session.commit()

    return jsonify({
        'message': 'Clocked out successfully',
        'attendance': attendance.to_dict()
    })


@employee_bp.route('/status', methods=['GET'])
def get_clock_status():
    """Get current clock status for the logged in employee"""
    employee_id = session.get('employee_id')
    if not employee_id:
        return jsonify({'error': 'Not logged in'}), 401

    today = date.today()

    attendance = Attendance.query.filter_by(
        employee_id=employee_id,
        date=today
    ).first()

    if not attendance:
        return jsonify({
            'status': 'not_clocked_in',
            'attendance': None
        })

    if attendance.clock_in and not attendance.clock_out:
        return jsonify({
            'status': 'clocked_in',
            'attendance': attendance.to_dict()
        })

    return jsonify({
        'status': 'clocked_out',
        'attendance': attendance.to_dict()
    })


@employee_bp.route('/my-hours', methods=['GET'])
def get_my_hours():
    """Get working hours for the current employee"""
    employee_id = session.get('employee_id')
    if not employee_id:
        return jsonify({'error': 'Not logged in'}), 401

    year = request.args.get('year', type=int, default=date.today().year)
    month = request.args.get('month', type=int, default=date.today().month)

    attendances = Attendance.query.filter(
        Attendance.employee_id == employee_id,
        extract('year', Attendance.date) == year,
        extract('month', Attendance.date) == month
    ).order_by(Attendance.date).all()

    total_hours = 0
    records = []

    for att in attendances:
        record = att.to_dict()
        if att.clock_in and att.clock_out:
            delta = att.clock_out - att.clock_in
            hours = delta.total_seconds() / 3600
            total_hours += hours
            record['hours'] = round(hours, 2)
        records.append(record)

    employee = Employee.query.get(employee_id)

    return jsonify({
        'year': year,
        'month': month,
        'total_hours': round(total_hours, 2),
        'total_days': len([r for r in records if r.get('hours')]),
        'hourly_wage': employee.hourly_wage if employee else 0,
        'estimated_salary': round(total_hours * (employee.hourly_wage if employee else 0), 2),
        'records': records
    })


@employee_bp.route('/my-schedule', methods=['GET'])
def get_my_schedule():
    """Get schedule for the current employee"""
    employee_id = session.get('employee_id')
    if not employee_id:
        return jsonify({'error': 'Not logged in'}), 401

    # Get schedules from today onwards
    today = date.today()

    schedules = Schedule.query.filter(
        Schedule.employee_id == employee_id,
        Schedule.date >= today
    ).order_by(Schedule.date).all()

    return jsonify({
        'schedules': [s.to_dict() for s in schedules]
    })


@employee_bp.route('/my-schedule/month', methods=['GET'])
def get_my_monthly_schedule():
    """Get schedule for a specific month"""
    employee_id = session.get('employee_id')
    if not employee_id:
        return jsonify({'error': 'Not logged in'}), 401

    year = request.args.get('year', type=int, default=date.today().year)
    month = request.args.get('month', type=int, default=date.today().month)

    schedules = Schedule.query.filter(
        Schedule.employee_id == employee_id,
        extract('year', Schedule.date) == year,
        extract('month', Schedule.date) == month
    ).order_by(Schedule.date).all()

    return jsonify({
        'year': year,
        'month': month,
        'schedules': [s.to_dict() for s in schedules]
    })
