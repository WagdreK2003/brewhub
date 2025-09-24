from flask import Flask, request, jsonify, send_from_directory
from models import db, MenuItem, InventoryItem, Order
import os

# Note: If you encounter an "Import 'flask' could not be resolved" error,
# you likely need to install the Flask library.
# Open your terminal and run the following command:
# pip install Flask Flask-SQLAlchemy

# The `__file__` variable in Python is a special variable that holds the path of the Python file being executed.
# In this case, it helps Flask locate the root path for the application.
app = Flask(__name__)
# Load configuration from the config.py file
app.config.from_object('config.Config')

# Initialize the database with the Flask app
db.init_app(app)

# This block ensures that the database tables are created before the first request.
with app.app_context():
    db.create_all()

# --- API Endpoints ---
@app.route('/')
def serve_frontend():
    return send_from_directory(os.path.dirname(__file__), 'index.html')

@app.route('/api/menu_items', methods=['GET', 'POST'])
def handle_menu_items():
    if request.method == 'GET':
        # Retrieve all menu items from the database
        menu_items = MenuItem.query.all()
        # Convert the list of MenuItem objects to a list of dictionaries
        return jsonify([item.to_dict() for item in menu_items])
    
    elif request.method == 'POST':
        # Get JSON data from the request body
        data = request.get_json()
        try:
            # Create a new MenuItem object from the received data
            new_item = MenuItem(
                name=data['name'],
                price=data['price'],
                category=data.get('category', ''),
                description=data.get('description', ''),
                image=data.get('image', '')   
            )
            # Add the new item to the database session and commit the transaction
            db.session.add(new_item)
            db.session.commit()
            return jsonify(new_item.to_dict()), 201
        except KeyError:
            # Handle cases where required data is missing from the request
            return jsonify({'error': 'Missing required fields'}), 400

@app.route('/api/menu_items/<int:item_id>', methods=['DELETE'])
def delete_menu_item(item_id):
    # Find the menu item by its ID
    item = MenuItem.query.get_or_404(item_id)
    # Delete the item from the database
    db.session.delete(item)
    db.session.commit()
    return jsonify({'message': 'Menu item deleted'}), 200

@app.route('/api/inventory', methods=['GET', 'POST'])
def handle_inventory():
    if request.method == 'GET':
        # Retrieve all inventory items
        inventory_items = InventoryItem.query.all()
        return jsonify([item.to_dict() for item in inventory_items])
    
    elif request.method == 'POST':
        data = request.get_json()
        try:
            # Create a new InventoryItem
            new_item = InventoryItem(
                name=data['name'],
                quantity=data['quantity'],
                unit=data['unit']
            )
            db.session.add(new_item)
            db.session.commit()
            return jsonify(new_item.to_dict()), 201
        except KeyError:
            return jsonify({'error': 'Missing required fields'}), 400

@app.route('/api/inventory/<int:item_id>', methods=['PUT'])
def update_inventory_item(item_id):
    # Find the inventory item by ID
    item = InventoryItem.query.get_or_404(item_id)
    data = request.get_json()
    
    # Update the item's quantity
    if 'quantity' in data:
        item.quantity = data['quantity']
        db.session.commit()
        return jsonify(item.to_dict()), 200
    
    return jsonify({'error': 'No quantity provided for update'}), 400

@app.route('/api/orders', methods=['GET', 'POST'])
def handle_orders():
    if request.method == 'GET':
        # Retrieve all orders
        orders = Order.query.all()
        return jsonify([order.to_dict() for order in orders])
    
    elif request.method == 'POST':
        data = request.get_json()
        try:
            # Create a new Order from the data
            new_order = Order(
                items=data['items'],
                total_price=data['total_price'],
                status=data['status']
            )
            db.session.add(new_order)
            db.session.commit()
            return jsonify(new_order.to_dict()), 201
        except KeyError:
            return jsonify({'error': 'Missing required fields'}), 400

# This part is crucial for running the development server.
# The `if __name__ == '__main__':` block ensures that the code inside it
# only runs when the script is executed directly, not when it's imported as a module.
if __name__ == '__main__':
    app.run(debug=True)
