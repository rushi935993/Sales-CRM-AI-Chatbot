# database/mysql_connection.py
import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

load_dotenv()

class MySQLConnection:
    def __init__(self):
        self.config = {
            'host': os.getenv('MYSQL_HOST', 'localhost'),
            'user': os.getenv('MYSQL_USER', 'root'),
            'password': os.getenv('MYSQL_PASSWORD', ''),
            'database': os.getenv('MYSQL_DATABASE', 'chatbot_db'),
            'port': os.getenv('MYSQL_PORT', 3306)
        }
    
    def get_connection(self):
        """Get MySQL connection"""
        try:
            connection = mysql.connector.connect(**self.config)
            return connection
        except Error as e:
            print(f"❌ MySQL Connection Error: {e}")
            return None
    
    def save_customer(self, customer_data):
        """Save customer to MySQL"""
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor()
                
                cursor.execute("""
                    INSERT INTO customers 
                    (name, email, phone, organization, role, equipment_interest, budget_range)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (
                    customer_data['name'],
                    customer_data['email'],
                    customer_data['phone'],
                    customer_data['organization'],
                    customer_data['role'],
                    customer_data['equipment_interest'],
                    customer_data['budget_range']
                ))
                
                customer_id = cursor.lastrowid
                connection.commit()
                cursor.close()
                connection.close()
                
                return customer_id
                
            except Error as e:
                print(f"❌ Error saving customer: {e}")
                return None
    
    def get_customer_by_email(self, email):
        """Get customer by email"""
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                cursor.execute("SELECT * FROM customers WHERE email = %s", (email,))
                customer = cursor.fetchone()
                cursor.close()
                connection.close()
                return customer
            except Error as e:
                print(f"❌ Error fetching customer: {e}")
                return None
    
    def save_conversation(self, conversation_data):
        """Save conversation to MySQL"""
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor()
                
                cursor.execute("""
                    INSERT INTO conversations 
                    (customer_id, conversation_id, message_count, avg_genuineness_score, final_stage)
                    VALUES (%s, %s, %s, %s, %s)
                """, (
                    conversation_data['customer_id'],
                    conversation_data['conversation_id'],
                    conversation_data['message_count'],
                    conversation_data['avg_genuineness_score'],
                    conversation_data['final_stage']
                ))
                
                connection.commit()
                cursor.close()
                connection.close()
                return True
                
            except Error as e:
                print(f"❌ Error saving conversation: {e}")
                return False

mysql_connection = MySQLConnection()