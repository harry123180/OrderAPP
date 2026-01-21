from flask import request, jsonify
from datetime import datetime
from . import customer_bp
from backend.models import db, Table, MenuItem, Order, OrderItem


@customer_bp.route('/menu', methods=['GET'])
def get_menu():
    """Get available menu items for customers"""
    items = MenuItem.query.filter_by(is_available=True).all()

    # Group by category
    categories = {}
    for item in items:
        category = item.category or 'Other'
        if category not in categories:
            categories[category] = []
        categories[category].append(item.to_dict())

    return jsonify({
        'items': [i.to_dict() for i in items],
        'categories': categories
    })


@customer_bp.route('/orders', methods=['POST'])
def create_order():
    """Submit a new order from customer"""
    data = request.get_json()

    table_number = data.get('table_number')
    items = data.get('items', [])

    if not table_number:
        return jsonify({'error': 'Table number is required'}), 400

    if not items:
        return jsonify({'error': 'Order must have at least one item'}), 400

    # Find table
    table = Table.query.filter_by(table_number=table_number, is_active=True).first()
    if not table:
        return jsonify({'error': 'Invalid table number'}), 400

    # Check if table already has pending order
    existing_order = Order.query.filter_by(
        table_id=table.id,
        status='pending'
    ).first()

    if existing_order:
        # Add to existing order
        order = existing_order
    else:
        # Create new order
        order = Order(table_id=table.id)
        db.session.add(order)
        db.session.flush()

    # Add items
    for item_data in items:
        menu_item_id = item_data.get('menu_item_id')
        quantity = item_data.get('quantity', 1)

        menu_item = MenuItem.query.get(menu_item_id)
        if not menu_item or not menu_item.is_available:
            continue

        # Check if item already in order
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

    # Calculate total
    db.session.flush()
    order.total_amount = sum(item.quantity * item.price for item in order.items)

    db.session.commit()

    return jsonify({
        'message': 'Order submitted successfully',
        'order': order.to_dict()
    }), 201


@customer_bp.route('/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    """Get order details"""
    order = Order.query.get_or_404(order_id)
    return jsonify({'order': order.to_dict()})


@customer_bp.route('/table/<int:table_number>/order', methods=['GET'])
def get_table_current_order(table_number):
    """Get current pending order for a table"""
    table = Table.query.filter_by(table_number=table_number, is_active=True).first()
    if not table:
        return jsonify({'error': 'Invalid table number'}), 400

    order = Order.query.filter_by(
        table_id=table.id,
        status='pending'
    ).first()

    if not order:
        return jsonify({'order': None})

    return jsonify({'order': order.to_dict()})


@customer_bp.route('/orders/<int:order_id>/items', methods=['POST'])
def add_to_order(order_id):
    """Add more items to an existing order"""
    order = Order.query.get_or_404(order_id)

    if order.status != 'pending':
        return jsonify({'error': 'Order is not pending'}), 400

    data = request.get_json()
    items = data.get('items', [])

    for item_data in items:
        menu_item_id = item_data.get('menu_item_id')
        quantity = item_data.get('quantity', 1)

        menu_item = MenuItem.query.get(menu_item_id)
        if not menu_item or not menu_item.is_available:
            continue

        # Check if item already in order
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
        'message': 'Items added successfully',
        'order': order.to_dict()
    })
