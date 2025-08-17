from flask import Flask, request, jsonify, render_template
import mysql.connector

app = Flask(__name__)

# Function to create a connection to MySQL database
def create_connection():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='root',
        database='zomato',
        auth_plugin='mysql_native_password'

    )

# Home route: renders the index.html page
@app.route('/')
def home():
    return render_template('index.html')

# Place order route: handles form submissions
@app.route('/place_order', methods=['POST'])  # FIXED typo '@app.rounte'
def place_order():  # FIXED function name
    connection = None
    cursor = None
    try:
        # Get data from form submission
        biriyani_quantity = request.form.get('biriyani_quantity', 0)
        paneer_quantity = request.form.get('paneer_quantity', 0)
        butter_chicken_quantity = request.form.get('butter_chicken_quantity', 0)
        delivery_address = request.form.get('address')

        # Build cart
        cart = []
        if int(biriyani_quantity) > 0:
            cart.append(('Biriyani', int(biriyani_quantity)))
        if int(paneer_quantity) > 0:
            cart.append(('Paneer', int(paneer_quantity)))
        if int(butter_chicken_quantity) > 0:
            cart.append(('Butter Chicken', int(butter_chicken_quantity)))

        # Check if cart or address is invalid
        if not cart or not delivery_address:
            return jsonify({"error": "Cart is empty or address is missing."}), 400

        # Connect to database
        connection = create_connection()
        cursor = connection.cursor()

        for item_name, quantity in cart:
            cursor.execute("SELECT item_id FROM items WHERE item_name = %s", (item_name,))
            result = cursor.fetchone()

            if not result:
                return jsonify({"error": f"Item '{item_name}' not found"}), 400

            item_id = result[0]
            user_id = 1  # Assuming static user for now

            # Insert order into 'orders' table
            sql = """
                INSERT INTO orders (user_id, item_id, quantity, delivery_address)
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(sql, (user_id, item_id, quantity, delivery_address))

        # Commit changes
        connection.commit()
        return jsonify({"message": "Order placed successfully!"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

# Run the app
if __name__ == '__main__':
    app.run(debug=True)
