from flask import Flask, jsonify, request
from flask_cors import CORS
from models import db, Order, OrderItem
from sqlalchemy.exc import SQLAlchemyError

# Single Responsibility Principle: Each function has a single responsibility
# Open/Closed Principle: Functions are open for extension but closed for modification
# Dependency Inversion Principle: High-level modules don't depend on low-level modules, both depend on abstractions

def create_app():
    """
    Create and configure the Flask application.
    """
    app = Flask(__name__)
    CORS(app)

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///orders.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    return app

app = create_app()

@app.route("/api/store_order/<int:user_id>/<int:order_no>/<int:product_id>/<int:quantity>", methods=["POST"])
def store_order_detail(user_id, order_no, product_id, quantity):
    """
    Store order details in the database.
    """
    get_or_create_order(user_id, order_no)
    create_order_item(user_id, order_no, product_id, quantity)
    db.session.commit()
    return jsonify({"message": "Order has been successfully added to the database"}), 201
    

def get_or_create_order(user_id, order_no):
    """
    create a new order.
    """
    order = Order(user_id=user_id, order_no=order_no)
    db.session.add(order)

def create_order_item(user_id, order_no, product_id, quantity):
    """
    Create a new order item.
    """
    order_item = OrderItem(
        user_id=user_id,
        order_no=order_no,
        product_id=product_id,
        quantity=quantity
    )
    db.session.add(order_item)

@app.route("/api/orders/<int:user_id>", methods=["GET"])
def user_orders(user_id):
    """
    Retrieve all orders for a specific user.
    """
    try:
        users_orderitems = get_user_orderitems(user_id)
        orderitem_list = [create_orderitem_dict(item) for item in users_orderitems]
        return jsonify(orderitem_list), 200
    except SQLAlchemyError as e:
        return jsonify({"error": "Database error occurred", "details": str(e)}), 500

def get_user_orderitems(user_id):
    """
    Retrieve order items for a specific user, ordered by order number.
    """
    return OrderItem.query.filter_by(user_id=user_id).order_by(OrderItem.order_no).all()

def create_orderitem_dict(item):
    """
    Create a dictionary representation of an order item.
    """
    return {
        "order_no": item.order_no,
        "product_id": item.product_id,
        "quantity": item.quantity,
    }

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8004, debug=True)