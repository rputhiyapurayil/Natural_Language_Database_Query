"""
Database Setup Script
Creates tables and populates with sample data for testing
"""
import os
from datetime import datetime, timedelta
import random
from models import create_tables, SessionLocal, Customer, Product, Order, OrderItem
from dotenv import load_dotenv

load_dotenv()

def create_sample_data():
    """Create sample data for testing"""
    db = SessionLocal()
    
    try:
        # Check if data already exists
        if db.query(Customer).count() > 0:
            print("Sample data already exists. Skipping data creation.")
            return
        
        print("Creating sample data...")
        
        # Create customers
        customers_data = [
            {"name": "John Smith", "email": "john.smith@email.com", "phone": "555-0101", 
             "address": "123 Main St", "city": "New York", "state": "New York", "country": "USA"},
            {"name": "Sarah Johnson", "email": "sarah.johnson@email.com", "phone": "555-0102", 
             "address": "456 Oak Ave", "city": "Los Angeles", "state": "California", "country": "USA"},
            {"name": "Mike Davis", "email": "mike.davis@email.com", "phone": "555-0103", 
             "address": "789 Pine Rd", "city": "Chicago", "state": "Illinois", "country": "USA"},
            {"name": "Emily Brown", "email": "emily.brown@email.com", "phone": "555-0104", 
             "address": "321 Elm St", "city": "Houston", "state": "Texas", "country": "USA"},
            {"name": "David Wilson", "email": "david.wilson@email.com", "phone": "555-0105", 
             "address": "654 Maple Dr", "city": "Phoenix", "state": "Arizona", "country": "USA"},
            {"name": "Lisa Anderson", "email": "lisa.anderson@email.com", "phone": "555-0106", 
             "address": "987 Cedar Ln", "city": "Philadelphia", "state": "Pennsylvania", "country": "USA"},
            {"name": "Robert Taylor", "email": "robert.taylor@email.com", "phone": "555-0107", 
             "address": "147 Birch St", "city": "San Antonio", "state": "Texas", "country": "USA"},
            {"name": "Jennifer Martinez", "email": "jennifer.martinez@email.com", "phone": "555-0108", 
             "address": "258 Spruce Ave", "city": "San Diego", "state": "California", "country": "USA"},
            {"name": "William Garcia", "email": "william.garcia@email.com", "phone": "555-0109", 
             "address": "369 Willow Rd", "city": "Dallas", "state": "Texas", "country": "USA"},
            {"name": "Amanda Rodriguez", "email": "amanda.rodriguez@email.com", "phone": "555-0110", 
             "address": "741 Poplar St", "city": "San Jose", "state": "California", "country": "USA"}
        ]
        
        customers = []
        for data in customers_data:
            customer = Customer(**data)
            db.add(customer)
            customers.append(customer)
        
        db.commit()
        print(f"Created {len(customers)} customers")
        
        # Create products
        products_data = [
            {"name": "Laptop Pro 15", "description": "High-performance laptop with 16GB RAM", 
             "price": 1299.99, "category": "Electronics", "stock_quantity": 25, "sku": "LAP001"},
            {"name": "Wireless Mouse", "description": "Ergonomic wireless mouse", 
             "price": 29.99, "category": "Electronics", "stock_quantity": 150, "sku": "MOU001"},
            {"name": "Mechanical Keyboard", "description": "RGB mechanical gaming keyboard", 
             "price": 149.99, "category": "Electronics", "stock_quantity": 45, "sku": "KEY001"},
            {"name": "Monitor 27\"", "description": "4K Ultra HD monitor", 
             "price": 399.99, "category": "Electronics", "stock_quantity": 30, "sku": "MON001"},
            {"name": "Office Chair", "description": "Ergonomic office chair", 
             "price": 199.99, "category": "Furniture", "stock_quantity": 20, "sku": "CHA001"},
            {"name": "Desk Lamp", "description": "LED desk lamp with adjustable brightness", 
             "price": 49.99, "category": "Furniture", "stock_quantity": 75, "sku": "LAM001"},
            {"name": "Coffee Mug", "description": "Ceramic coffee mug", 
             "price": 12.99, "category": "Kitchen", "stock_quantity": 200, "sku": "MUG001"},
            {"name": "Water Bottle", "description": "Insulated stainless steel water bottle", 
             "price": 24.99, "category": "Kitchen", "stock_quantity": 100, "sku": "BOT001"},
            {"name": "Notebook Set", "description": "Set of 3 spiral notebooks", 
             "price": 19.99, "category": "Office Supplies", "stock_quantity": 80, "sku": "NOT001"},
            {"name": "Pen Set", "description": "Set of 12 ballpoint pens", 
             "price": 8.99, "category": "Office Supplies", "stock_quantity": 300, "sku": "PEN001"}
        ]
        
        products = []
        for data in products_data:
            product = Product(**data)
            db.add(product)
            products.append(product)
        
        db.commit()
        print(f"Created {len(products)} products")
        
        # Create orders
        orders = []
        order_statuses = ["pending", "completed", "cancelled"]
        
        for i in range(50):  # Create 50 orders
            customer = random.choice(customers)
            order_date = datetime.now() - timedelta(days=random.randint(1, 90))
            
            # Create order
            order = Order(
                customer_id=customer.id,
                order_date=order_date,
                total_amount=0,  # Will be calculated
                status=random.choice(order_statuses),
                shipping_address=customer.address,
                notes=f"Order #{i+1}"
            )
            db.add(order)
            db.flush()  # Get the order ID
            
            # Create order items
            num_items = random.randint(1, 5)
            order_total = 0
            
            for j in range(num_items):
                product = random.choice(products)
                quantity = random.randint(1, 3)
                unit_price = product.price
                total_price = unit_price * quantity
                
                order_item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=quantity,
                    unit_price=unit_price,
                    total_price=total_price
                )
                db.add(order_item)
                order_total += total_price
            
            # Update order total
            order.total_amount = order_total
            orders.append(order)
        
        db.commit()
        print(f"Created {len(orders)} orders with order items")
        
        print("Sample data creation completed successfully!")
        
    except Exception as e:
        print(f"Error creating sample data: {str(e)}")
        db.rollback()
    finally:
        db.close()

def main():
    """Main setup function"""
    print("Setting up database...")
    
    # Create tables
    create_tables()
    print("Database tables created successfully!")
    
    # Create sample data
    create_sample_data()
    
    print("\nDatabase setup completed!")
    print("You can now start the application with: uvicorn main:app --reload")

if __name__ == "__main__":
    main()
