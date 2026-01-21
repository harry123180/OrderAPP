from flask import request, jsonify, send_file
from datetime import datetime, date
from . import admin_bp
from backend.models import db, Employee, Table, MenuItem, Schedule, BusinessHours
from backend.services.qrcode_service import generate_table_qrcode, get_qrcode_path, qrcode_exists
from backend.services.report_service import get_daily_report, get_monthly_report
from backend.services.salary_service import get_all_salaries, generate_salary_slip


# ============ Employee Management ============

@admin_bp.route('/employees', methods=['GET'])
def get_employees():
    """Get all employees"""
    include_inactive = request.args.get('include_inactive', 'false').lower() == 'true'

    query = Employee.query
    if not include_inactive:
        query = query.filter_by(is_active=True)

    employees = query.all()
    return jsonify({'employees': [e.to_dict() for e in employees]})


@admin_bp.route('/employees', methods=['POST'])
def create_employee():
    """Create a new employee"""
    data = request.get_json()

    if not data.get('name'):
        return jsonify({'error': 'Name is required'}), 400

    employee = Employee(
        name=data['name'],
        role=data.get('role', 'staff'),
        hourly_wage=data.get('hourly_wage', 0)
    )

    db.session.add(employee)
    db.session.commit()

    return jsonify({
        'message': 'Employee created successfully',
        'employee': employee.to_dict()
    }), 201


@admin_bp.route('/employees/<int:id>', methods=['PUT'])
def update_employee(id):
    """Update an employee"""
    employee = Employee.query.get_or_404(id)
    data = request.get_json()

    if 'name' in data:
        employee.name = data['name']
    if 'role' in data:
        employee.role = data['role']
    if 'hourly_wage' in data:
        employee.hourly_wage = data['hourly_wage']

    db.session.commit()

    return jsonify({
        'message': 'Employee updated successfully',
        'employee': employee.to_dict()
    })


@admin_bp.route('/employees/<int:id>/archive', methods=['PUT'])
def archive_employee(id):
    """Archive (deactivate) an employee"""
    employee = Employee.query.get_or_404(id)
    employee.is_active = False
    db.session.commit()

    return jsonify({
        'message': 'Employee archived successfully',
        'employee': employee.to_dict()
    })


# ============ Table Management ============

@admin_bp.route('/tables', methods=['GET'])
def get_tables():
    """Get all tables"""
    tables = Table.query.filter_by(is_active=True).order_by(Table.table_number).all()
    return jsonify({'tables': [t.to_dict() for t in tables]})


@admin_bp.route('/tables', methods=['POST'])
def create_table():
    """Create a new table"""
    data = request.get_json()

    if not data.get('table_number'):
        return jsonify({'error': 'Table number is required'}), 400

    # Check for duplicate
    existing = Table.query.filter_by(table_number=data['table_number']).first()
    if existing:
        return jsonify({'error': 'Table number already exists'}), 400

    table = Table(table_number=data['table_number'])
    db.session.add(table)
    db.session.commit()

    return jsonify({
        'message': 'Table created successfully',
        'table': table.to_dict()
    }), 201


@admin_bp.route('/tables/<int:id>', methods=['DELETE'])
def delete_table(id):
    """Delete (deactivate) a table"""
    table = Table.query.get_or_404(id)
    table.is_active = False
    db.session.commit()

    return jsonify({'message': 'Table deleted successfully'})


@admin_bp.route('/tables/batch', methods=['POST'])
def create_tables_batch():
    """Create multiple tables at once"""
    data = request.get_json()
    count = data.get('count', 0)
    start_from = data.get('start_from', 1)

    if count <= 0:
        return jsonify({'error': 'Count must be greater than 0'}), 400

    created = []
    for i in range(count):
        table_number = start_from + i
        existing = Table.query.filter_by(table_number=table_number).first()
        if not existing:
            table = Table(table_number=table_number)
            db.session.add(table)
            created.append(table_number)

    db.session.commit()

    return jsonify({
        'message': f'Created {len(created)} tables',
        'created_tables': created
    }), 201


# ============ Menu Management ============

@admin_bp.route('/menu', methods=['GET'])
def get_menu():
    """Get all menu items"""
    items = MenuItem.query.filter_by(is_available=True).all()
    return jsonify({'items': [i.to_dict() for i in items]})


@admin_bp.route('/menu', methods=['POST'])
def create_menu_item():
    """Create a new menu item"""
    data = request.get_json()

    if not data.get('name') or data.get('price') is None:
        return jsonify({'error': 'Name and price are required'}), 400

    item = MenuItem(
        name=data['name'],
        price=data['price'],
        category=data.get('category')
    )

    db.session.add(item)
    db.session.commit()

    return jsonify({
        'message': 'Menu item created successfully',
        'item': item.to_dict()
    }), 201


@admin_bp.route('/menu/<int:id>', methods=['PUT'])
def update_menu_item(id):
    """Update a menu item"""
    item = MenuItem.query.get_or_404(id)
    data = request.get_json()

    if 'name' in data:
        item.name = data['name']
    if 'price' in data:
        item.price = data['price']
    if 'category' in data:
        item.category = data['category']
    if 'is_available' in data:
        item.is_available = data['is_available']

    db.session.commit()

    return jsonify({
        'message': 'Menu item updated successfully',
        'item': item.to_dict()
    })


@admin_bp.route('/menu/<int:id>', methods=['DELETE'])
def delete_menu_item(id):
    """Delete (hide) a menu item"""
    item = MenuItem.query.get_or_404(id)
    item.is_available = False
    db.session.commit()

    return jsonify({'message': 'Menu item deleted successfully'})


# ============ QR Code Management ============

@admin_bp.route('/qrcode/<int:table_id>', methods=['GET'])
def get_qrcode(table_id):
    """Generate or get QR code for a table"""
    table = Table.query.get_or_404(table_id)

    # Generate QR code
    filepath = generate_table_qrcode(table.table_number)

    return send_file(filepath, mimetype='image/png')


@admin_bp.route('/qrcode/<int:table_id>/download', methods=['GET'])
def download_qrcode(table_id):
    """Download QR code for a table"""
    table = Table.query.get_or_404(table_id)

    # Generate QR code if not exists
    filepath = generate_table_qrcode(table.table_number)

    return send_file(
        filepath,
        mimetype='image/png',
        as_attachment=True,
        download_name=f'table_{table.table_number}_qrcode.png'
    )


# ============ Reports ============

@admin_bp.route('/reports/daily', methods=['GET'])
def daily_report():
    """Get daily sales report"""
    date_str = request.args.get('date')
    if date_str:
        report_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    else:
        report_date = date.today()

    report = get_daily_report(report_date)
    return jsonify(report)


@admin_bp.route('/reports/monthly', methods=['GET'])
def monthly_report():
    """Get monthly sales report"""
    year = request.args.get('year', type=int, default=date.today().year)
    month = request.args.get('month', type=int, default=date.today().month)

    report = get_monthly_report(year, month)
    return jsonify(report)


# ============ Schedules ============

@admin_bp.route('/schedules', methods=['GET'])
def get_schedules():
    """Get schedules for a date range"""
    start_str = request.args.get('start')
    end_str = request.args.get('end')

    query = Schedule.query

    if start_str:
        start_date = datetime.strptime(start_str, '%Y-%m-%d').date()
        query = query.filter(Schedule.date >= start_date)

    if end_str:
        end_date = datetime.strptime(end_str, '%Y-%m-%d').date()
        query = query.filter(Schedule.date <= end_date)

    schedules = query.order_by(Schedule.date).all()
    return jsonify({'schedules': [s.to_dict() for s in schedules]})


@admin_bp.route('/schedules', methods=['POST'])
def create_schedule():
    """Create or update a schedule entry"""
    data = request.get_json()

    if not all(k in data for k in ['employee_id', 'date', 'shift']):
        return jsonify({'error': 'employee_id, date, and shift are required'}), 400

    schedule_date = datetime.strptime(data['date'], '%Y-%m-%d').date()

    # Check for existing schedule
    existing = Schedule.query.filter_by(
        employee_id=data['employee_id'],
        date=schedule_date
    ).first()

    if existing:
        existing.shift = data['shift']
        schedule = existing
    else:
        schedule = Schedule(
            employee_id=data['employee_id'],
            date=schedule_date,
            shift=data['shift']
        )
        db.session.add(schedule)

    db.session.commit()

    return jsonify({
        'message': 'Schedule saved successfully',
        'schedule': schedule.to_dict()
    }), 201


@admin_bp.route('/schedules/<int:id>', methods=['DELETE'])
def delete_schedule(id):
    """Delete a schedule entry"""
    schedule = Schedule.query.get_or_404(id)
    db.session.delete(schedule)
    db.session.commit()

    return jsonify({'message': 'Schedule deleted successfully'})


# ============ Business Hours ============

@admin_bp.route('/business-hours', methods=['GET'])
def get_business_hours():
    """Get business hours configuration"""
    hours = BusinessHours.query.first()
    if not hours:
        # Create default
        hours = BusinessHours()
        db.session.add(hours)
        db.session.commit()

    return jsonify(hours.to_dict())


@admin_bp.route('/business-hours', methods=['POST'])
def update_business_hours():
    """Update business hours configuration"""
    data = request.get_json()

    hours = BusinessHours.query.first()
    if not hours:
        hours = BusinessHours()
        db.session.add(hours)

    if 'morning_start' in data:
        hours.morning_start = data['morning_start']
    if 'morning_end' in data:
        hours.morning_end = data['morning_end']
    if 'evening_start' in data:
        hours.evening_start = data['evening_start']
    if 'evening_end' in data:
        hours.evening_end = data['evening_end']
    if 'closed_dates' in data:
        hours.set_closed_dates(data['closed_dates'])

    db.session.commit()

    return jsonify({
        'message': 'Business hours updated successfully',
        'business_hours': hours.to_dict()
    })


# ============ Salary ============

@admin_bp.route('/salary/<int:year>/<int:month>', methods=['GET'])
def get_salary_report(year, month):
    """Get salary report for all employees"""
    report = get_all_salaries(year, month)
    return jsonify(report)


@admin_bp.route('/salary/<int:employee_id>/<int:year>/<int:month>', methods=['GET'])
def get_employee_salary(employee_id, year, month):
    """Get salary slip for a specific employee"""
    slip = generate_salary_slip(employee_id, year, month)
    if not slip:
        return jsonify({'error': 'Employee not found'}), 404

    return jsonify(slip)
