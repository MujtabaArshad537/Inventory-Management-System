CREATE DATABASE IF NOT EXISTS Enterprise_IMS;
USE Enterprise_IMS;


DROP TABLE IF EXISTS inventory_logs;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS suppliers;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS warehouses;


CREATE TABLE warehouses (
    warehouse_id INT AUTO_INCREMENT PRIMARY KEY,
    warehouse_name VARCHAR(100) NOT NULL UNIQUE,
    city VARCHAR(50) NOT NULL
);

CREATE TABLE categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    location_aisle VARCHAR(50) NOT NULL
);


CREATE TABLE suppliers (
    supplier_id INT AUTO_INCREMENT PRIMARY KEY,
    supplier_name VARCHAR(150) NOT NULL UNIQUE,
    contact_email VARCHAR(100) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Active'
);

CREATE TABLE products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(150) NOT NULL,
    category_id INT,
    supplier_id INT,
    warehouse_id INT,
    price DECIMAL(10,2) NOT NULL,
    quantity_in_stock INT NOT NULL DEFAULT 0 CHECK (quantity_in_stock >= 0),
    FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE CASCADE,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id) ON DELETE CASCADE,
    FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id) ON DELETE CASCADE
);

CREATE TABLE orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(150) NOT NULL,
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE order_items (
    order_item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT,
    product_id INT,
    quantity_ordered INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE	
);


CREATE TABLE inventory_logs (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT,
    action_performed VARCHAR(100),
    quantity_changed INT,
    log_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

DELIMITER $$


CREATE TRIGGER after_order_item_insert
AFTER INSERT ON order_items FOR EACH ROW
BEGIN
    UPDATE products 
    SET quantity_in_stock = quantity_in_stock - NEW.quantity_ordered
    WHERE product_id = NEW.product_id;
END$$


CREATE TRIGGER after_product_update_log
AFTER UPDATE ON products FOR EACH ROW
BEGIN
    IF OLD.quantity_in_stock <> NEW.quantity_in_stock THEN
        INSERT INTO inventory_logs(product_id, action_performed, quantity_changed)
        VALUES (NEW.product_id, CONCAT('STOCK LEVELS MODIFIED from ', OLD.quantity_in_stock, ' to ', NEW.quantity_in_stock), NEW.quantity_in_stock);
    END IF;
END$$

DELIMITER ;

INSERT INTO warehouses (warehouse_name, city) VALUES ('Central Hub Alpha', 'Karachi'), ('North Depot Beta', 'Lahore');
INSERT INTO categories (category_name, location_aisle) VALUES ('Computing Hardware', 'Aisle-A'), ('Mobile Devices', 'Aisle-B'), ('Networking Infrastructure', 'Aisle-C');
INSERT INTO suppliers (supplier_name, contact_email, status) VALUES ('Logitech Labs', 'vendor@logitech.com', 'Active'), ('Samsung Distribution', 'supply@samsung.com', 'Active'), ('Cisco Systems', 'orders@cisco.com', 'Active');
INSERT INTO products (product_name, category_id, supplier_id, warehouse_id, price, quantity_in_stock) VALUES 
('Wireless Mouse', 1, 1, 1, 25.00, 120), 
('Mechanical Keyboard', 1, 1, 1, 85.00, 45), 
('Samsung S25 Ultra', 2, 2, 2, 1200.00, 90);

SELECT * from products;
SELECT * from warehouses;
SELECT COUNT(product_id) AS Total_Products FROM products;
SELECT SUM(quantity_in_stock) AS Total_Stock_Volume FROM products;
SELECT AVG(price) AS Average_Product_Price FROM products;
SELECT MIN(price) AS Cheapest_Item_Price FROM products;
SELECT MAX(price) AS Most_Expensive_Item_Price FROM products;

SELECT c.category_name, COUNT(p.product_id) AS Number_of_Items, SUM(p.quantity_in_stock) AS Total_Stock
FROM products p
INNER JOIN categories c ON p.category_id = c.category_id
GROUP BY c.category_name;


SELECT w.warehouse_name, SUM(p.quantity_in_stock) AS Total_Warehouse_Stock
FROM products p
INNER JOIN warehouses w ON p.warehouse_id = w.warehouse_id
GROUP BY w.warehouse_name
HAVING SUM(p.quantity_in_stock) < 100;