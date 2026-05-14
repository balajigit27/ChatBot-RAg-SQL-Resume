# Sample Database Documentation

## Company Database Schema

### Users Table
- id (INT, Primary Key)
- username (VARCHAR)
- email (VARCHAR)
- created_at (TIMESTAMP)

### Products Table
- id (INT, Primary Key)
- name (VARCHAR)
- description (TEXT)
- price (DECIMAL)
- category (VARCHAR)
- stock (INT)

### Orders Table
- id (INT, Primary Key)
- user_id (INT, Foreign Key)
- total_amount (DECIMAL)
- status (VARCHAR)
- created_at (TIMESTAMP)

### Order Items Table
- id (INT, Primary Key)
- order_id (INT, Foreign Key)
- product_id (INT, Foreign Key)
- quantity (INT)
- price (DECIMAL)

## Sample Queries

### Get all products in category
```sql
SELECT * FROM products WHERE category = 'Electronics' ORDER BY price DESC;
```

### Customer order history
```sql
SELECT o.id, o.created_at, o.total_amount, o.status
FROM orders o
JOIN users u ON o.user_id = u.id
WHERE u.email = 'customer@example.com'
ORDER BY o.created_at DESC;
```

### Top selling products
```sql
SELECT p.id, p.name, SUM(oi.quantity) as total_sold
FROM products p
JOIN order_items oi ON p.id = oi.product_id
GROUP BY p.id, p.name
ORDER BY total_sold DESC
LIMIT 10;
```
