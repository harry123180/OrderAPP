from flask import request, jsonify, session
from datetime import datetime
from . import pos_bp
from backend.models import db, Table, Order, OrderItem, Employee


@pos_bp.route('/tables/status', methods=['GET'])
def get_tables_status():
    """Get all tables with their current order status"""
    tables = Table.query.filter_by(is_active=True).order_by(Table.table_number).all()

    result = []
    for table in tables:
        # Get pending orders for this table
        pending_order = Order.query.filter_by(
            table_id=table.id,
            status='pending'
        ).first()

        result.append({
            'id': table.id,
            'table_number': table.table_number,
            'has_order': pending_order is not None,
            'order_id': pending_order.id if pending_order else None,
            'order_amount': pending_order.total_amount if pending_order else 0,
            'order_time': pending_order.created_at.isoformat() if pending_order else None,
            'item_count': len(pending_order.items) if pending_order else 0
        })

    return jsonify({'tables': result})


@pos_bp.route('/orders/<int:table_id>', methods=['GET'])
def get_table_orders(table_id):
    """Get orders for a specific table"""
    table = Table.query.get_or_404(table_id)

    # Get pending order
    pending_order = Order.query.filter_by(
        table_id=table.id,
        status='pending'
    ).first()

    if not pending_order:
        return jsonify({
            'table': table.to_dict(),
            'order': None
        })

    return jsonify({
        'table': table.to_dict(),
        'order': pending_order.to_dict()
    })


@pos_bp.route('/checkout', methods=['POST'])
def checkout():
    """Process checkout for an order"""
    data = request.get_json()
    order_id = data.get('order_id')
    paid_amount = data.get('paid_amount', 0)

    if not order_id:
        return jsonify({'error': 'Order ID is required'}), 400

    order = Order.query.get_or_404(order_id)

    if order.status != 'pending':
        return jsonify({'error': 'Order is not pending'}), 400

    # Get current employee from session
    employee_id = session.get('employee_id')

    # Update order
    order.status = 'paid'
    order.paid_at = datetime.utcnow()
    order.paid_by = employee_id

    db.session.commit()

    # Calculate change
    change = paid_amount - order.total_amount if paid_amount >= order.total_amount else 0

    return jsonify({
        'message': 'Checkout successful',
        'order': order.to_dict(),
        'paid_amount': paid_amount,
        'change': change
    })


@pos_bp.route('/orders/<int:order_id>/cancel', methods=['POST'])
def cancel_order(order_id):
    """Cancel an order"""
    order = Order.query.get_or_404(order_id)

    if order.status != 'pending':
        return jsonify({'error': 'Order is not pending'}), 400

    order.status = 'cancelled'
    db.session.commit()

    return jsonify({
        'message': 'Order cancelled successfully',
        'order': order.to_dict()
    })


@pos_bp.route('/orders/<int:order_id>/items', methods=['POST'])
def add_order_item(order_id):
    """Add item to an existing order (for staff use)"""
    order = Order.query.get_or_404(order_id)

    if order.status != 'pending':
        return jsonify({'error': 'Order is not pending'}), 400

    data = request.get_json()
    menu_item_id = data.get('menu_item_id')
    quantity = data.get('quantity', 1)

    from backend.models import MenuItem
    menu_item = MenuItem.query.get_or_404(menu_item_id)

    # Check if item already exists in order
    existing_item = OrderItem.query.filter_by(
        order_id=order.id,
        menu_item_id=menu_item_id
    ).first()

    if existing_item:
        existing_item.quantity += quantity
    else:
        order_item = OrderItem(
            order_id=order.id,
            menu_item_id=menu_item_id,
            quantity=quantity,
            price=menu_item.price
        )
        db.session.add(order_item)

    # Recalculate total
    db.session.flush()
    order.total_amount = sum(item.quantity * item.price for item in order.items)
    db.session.commit()

    return jsonify({
        'message': 'Item added successfully',
        'order': order.to_dict()
    })


@pos_bp.route('/orders/<int:order_id>/items/<int:item_id>', methods=['DELETE'])
def remove_order_item(order_id, item_id):
    """Remove item from an order"""
    order = Order.query.get_or_404(order_id)

    if order.status != 'pending':
        return jsonify({'error': 'Order is not pending'}), 400

    item = OrderItem.query.filter_by(id=item_id, order_id=order_id).first_or_404()

    db.session.delete(item)

    # Recalculate total
    db.session.flush()
    order.total_amount = sum(i.quantity * i.price for i in order.items)
    db.session.commit()

    return jsonify({
        'message': 'Item removed successfully',
        'order': order.to_dict()
    })


@pos_bp.route('/quick-change', methods=['POST'])
def calculate_quick_change():
    """Calculate change for common denominations"""
    data = request.get_json()
    total = data.get('total', 0)

    # Common denominations in TWD
    denominations = [100, 500, 1000]

    suggestions = []
    for denom in denominations:
        if denom >= total:
            suggestions.append({
                'paid': denom,
                'change': denom - total
            })

    # Also add exact amount
    suggestions.insert(0, {
        'paid': total,
        'change': 0
    })

    return jsonify({'suggestions': suggestions})
