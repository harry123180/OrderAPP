from datetime import datetime, date, timedelta
from calendar import monthrange
from sqlalchemy import func, extract
from backend.models import db, Employee, Attendance


def calculate_employee_hours(employee_id: int, year: int, month: int):
    """
    Calculate total working hours for an employee in a month.

    Args:
        employee_id: The employee ID
        year: The year
        month: The month (1-12)

    Returns:
        Dictionary containing hours breakdown
    """
    attendances = Attendance.query.filter(
        Attendance.employee_id == employee_id,
        extract('year', Attendance.date) == year,
        extract('month', Attendance.date) == month,
        Attendance.clock_out.isnot(None)  # Only completed shifts
    ).all()

    total_hours = 0
    daily_records = []

    for attendance in attendances:
        if attendance.clock_in and attendance.clock_out:
            delta = attendance.clock_out - attendance.clock_in
            hours = delta.total_seconds() / 3600
            total_hours += hours
            daily_records.append({
                'date': attendance.date.isoformat(),
                'clock_in': attendance.clock_in.isoformat(),
                'clock_out': attendance.clock_out.isoformat(),
                'hours': round(hours, 2)
            })

    return {
        'employee_id': employee_id,
        'year': year,
        'month': month,
        'total_hours': round(total_hours, 2),
        'total_days': len(attendances),
        'daily_records': daily_records
    }


def calculate_monthly_salary(employee_id: int, year: int, month: int):
    """
    Calculate monthly salary for an employee.

    Args:
        employee_id: The employee ID
        year: The year
        month: The month (1-12)

    Returns:
        Dictionary containing salary information
    """
    employee = Employee.query.get(employee_id)
    if not employee:
        return None

    hours_data = calculate_employee_hours(employee_id, year, month)
    total_hours = hours_data['total_hours']
    hourly_wage = employee.hourly_wage

    gross_salary = total_hours * hourly_wage

    return {
        'employee_id': employee_id,
        'employee_name': employee.name,
        'year': year,
        'month': month,
        'hourly_wage': hourly_wage,
        'total_hours': total_hours,
        'total_days': hours_data['total_days'],
        'gross_salary': round(gross_salary, 2),
        'daily_records': hours_data['daily_records']
    }


def get_all_salaries(year: int, month: int):
    """
    Get salary report for all active employees.

    Args:
        year: The year
        month: The month (1-12)

    Returns:
        List of salary information for all employees
    """
    employees = Employee.query.filter_by(is_active=True).all()
    salaries = []

    for employee in employees:
        salary_data = calculate_monthly_salary(employee.id, year, month)
        if salary_data:
            salaries.append(salary_data)

    # Calculate totals
    total_hours = sum(s['total_hours'] for s in salaries)
    total_salary = sum(s['gross_salary'] for s in salaries)

    return {
        'year': year,
        'month': month,
        'employees': salaries,
        'total_hours': round(total_hours, 2),
        'total_salary': round(total_salary, 2)
    }


def generate_salary_slip(employee_id: int, year: int, month: int):
    """
    Generate a detailed salary slip for an employee.

    Args:
        employee_id: The employee ID
        year: The year
        month: The month (1-12)

    Returns:
        Dictionary containing salary slip data
    """
    salary_data = calculate_monthly_salary(employee_id, year, month)
    if not salary_data:
        return None

    # Get month date range
    _, last_day = monthrange(year, month)
    period_start = date(year, month, 1)
    period_end = date(year, month, last_day)

    return {
        **salary_data,
        'period_start': period_start.isoformat(),
        'period_end': period_end.isoformat(),
        'generated_at': datetime.now().isoformat()
    }
