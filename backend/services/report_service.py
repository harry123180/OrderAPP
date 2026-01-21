from datetime import datetime, date, timedelta
from sqlalchemy import func, extract
from backend.models import db, Order, OrderItem, MenuItem


def get_daily_report(report_date: date = None):
    """
    Generate daily sales report.

    Args:
        report_date: The date to generate report for (defaults to today)

    Returns:
        Dictionary containing daily report data
    """
    if report_date is None:
        report_date = date.today()

    # Get all paid orders for the date
    orders = Order.query.filter(
        func.date(Order.paid_at) == report_date,
        Order.status == 'paid'
    ).all()

    # Calculate totals
    total_revenue = sum(order.total_amount for order in orders)
    total_orders = len(orders)

    # Get hourly breakdown
    hourly_data = {}
    for hour in range(24):
        hourly_orders = [o for o in orders
                        if o.paid_at and o.paid_at.hour == hour]
        hourly_data[hour] = {
            'orders': len(hourly_orders),
            'revenue': sum(o.total_amount for o in hourly_orders)
        }

    # Get top selling items
    item_sales = {}
    for order in orders:
        for item in order.items:
            item_name = item.menu_item.name if item.menu_item else 'Unknown'
            if item_name not in item_sales:
                item_sales[item_name] = {'quantity': 0, 'revenue': 0}
            item_sales[item_name]['quantity'] += item.quantity
            item_sales[item_name]['revenue'] += item.quantity * item.price

    top_items = sorted(item_sales.items(),
                      key=lambda x: x[1]['revenue'],
                      reverse=True)[:10]

    return {
        'date': report_date.isoformat(),
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'average_order_value': total_revenue / total_orders if total_orders > 0 else 0,
        'hourly_data': hourly_data,
        'top_items': [{'name': name, **data} for name, data in top_items]
    }


def get_monthly_report(year: int, month: int):
    """
    Generate monthly sales report with daily breakdown.

    Args:
        year: The year
        month: The month (1-12)

    Returns:
        Dictionary containing monthly report data
    """
    # Get all paid orders for the month
    orders = Order.query.filter(
        extract('year', Order.paid_at) == year,
        extract('month', Order.paid_at) == month,
        Order.status == 'paid'
    ).all()

    # Calculate monthly totals
    total_revenue = sum(order.total_amount for order in orders)
    total_orders = len(orders)

    # Get daily breakdown (for heatmap)
    daily_data = {}
    for order in orders:
        if order.paid_at:
            day = order.paid_at.day
            if day not in daily_data:
                daily_data[day] = {'orders': 0, 'revenue': 0}
            daily_data[day]['orders'] += 1
            daily_data[day]['revenue'] += order.total_amount

    # Get category breakdown
    category_sales = {}
    for order in orders:
        for item in order.items:
            category = item.menu_item.category if item.menu_item else 'Other'
            category = category or 'Other'
            if category not in category_sales:
                category_sales[category] = {'quantity': 0, 'revenue': 0}
            category_sales[category]['quantity'] += item.quantity
            category_sales[category]['revenue'] += item.quantity * item.price

    return {
        'year': year,
        'month': month,
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'average_order_value': total_revenue / total_orders if total_orders > 0 else 0,
        'daily_data': daily_data,
        'category_breakdown': [{'category': cat, **data}
                              for cat, data in category_sales.items()]
    }


def get_time_range_report(start_date: date, end_date: date):
    """
    Generate report for a custom date range.

    Args:
        start_date: Start date
        end_date: End date

    Returns:
        Dictionary containing report data
    """
    orders = Order.query.filter(
        func.date(Order.paid_at) >= start_date,
        func.date(Order.paid_at) <= end_date,
        Order.status == 'paid'
    ).all()

    total_revenue = sum(order.total_amount for order in orders)
    total_orders = len(orders)

    return {
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat(),
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'average_order_value': total_revenue / total_orders if total_orders > 0 else 0,
        'days': (end_date - start_date).days + 1,
        'daily_average': total_revenue / ((end_date - start_date).days + 1)
    }
