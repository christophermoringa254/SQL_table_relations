"""
SQL Joins & Subqueries Lab
===========================
Analyst role for the sales rep team working with the Northwind CRM database.
Database file: data.sqlite

Tables (see ERD for relationships):
  employees, offices, customers, orders, orderdetails, products, payments
"""

import sqlite3
import pandas as pd

# ---------------------------------------------------------------------------
# Connect to the database
# ---------------------------------------------------------------------------
conn = sqlite3.connect("data.sqlite")

# Preview schema
schema = pd.read_sql("SELECT * FROM sqlite_master;", conn)
print("=== Database Schema ===")
print(schema, "\n")


# ---------------------------------------------------------------------------
# PART 1: Join and Filter
# ---------------------------------------------------------------------------

# Step 1 – First name, last name, and job title for all Boston employees
df_boston = pd.read_sql(
    """
    SELECT e.firstName, e.lastName, e.jobTitle
    FROM employees e
    JOIN offices o ON e.officeCode = o.officeCode
    WHERE o.city = 'Boston';
    """,
    conn,
)
print("=== Step 1: Employees in Boston ===")
print(df_boston, "\n")

# Step 2 – Offices that have zero employees (potential 'ghost' locations)
df_zero_emp = pd.read_sql(
    """
    SELECT o.officeCode, o.city
    FROM offices o
    LEFT JOIN employees e ON o.officeCode = e.officeCode
    WHERE e.employeeNumber IS NULL;
    """,
    conn,
)
print("=== Step 2: Offices with zero employees ===")
print(df_zero_emp, "\n")


# ---------------------------------------------------------------------------
# PART 2: Type of Join
# ---------------------------------------------------------------------------

# Step 3 – All employees with their office city and state (LEFT JOIN to
#           include employees without an assigned office), ordered by name
df_employee = pd.read_sql(
    """
    SELECT e.firstName, e.lastName, o.city, o.state
    FROM employees e
    LEFT JOIN offices o ON e.officeCode = o.officeCode
    ORDER BY e.firstName ASC, e.lastName ASC;
    """,
    conn,
)
print("=== Step 3: All employees with office location ===")
print(df_employee, "\n")

# Step 4 – Customers who have never placed an order (24 customers),
#           with contact info and their sales rep's employee number
df_contacts = pd.read_sql(
    """
    SELECT c.contactFirstName, c.contactLastName, c.phone,
           c.salesRepEmployeeNumber
    FROM customers c
    LEFT JOIN orders o ON c.customerNumber = o.customerNumber
    WHERE o.orderNumber IS NULL
    ORDER BY c.contactLastName ASC;
    """,
    conn,
)
print("=== Step 4: Customers with no orders ===")
print(df_contacts, "\n")


# ---------------------------------------------------------------------------
# PART 3: Built-in Function
# ---------------------------------------------------------------------------

# Step 5 – Customer contact names with payment amounts and dates,
#           sorted descending by payment amount (cast to REAL for correct sort)
df_payment = pd.read_sql(
    """
    SELECT c.contactFirstName, c.contactLastName, p.amount, p.paymentDate
    FROM customers c
    JOIN payments p ON c.customerNumber = p.customerNumber
    ORDER BY CAST(p.amount AS REAL) DESC;
    """,
    conn,
)
print("=== Step 5: Customer payments (highest first) ===")
print(df_payment, "\n")


# ---------------------------------------------------------------------------
# PART 4: Joining and Grouping
# ---------------------------------------------------------------------------

# Step 6 – Top 4 employees whose customers have an avg credit limit > 90k,
#           sorted by number of customers (high to low)
df_credit = pd.read_sql(
    """
    SELECT e.employeeNumber, e.firstName, e.lastName,
           COUNT(c.customerNumber) AS num_customers
    FROM employees e
    JOIN customers c ON e.employeeNumber = c.salesRepEmployeeNumber
    GROUP BY e.employeeNumber
    HAVING AVG(c.creditLimit) > 90000
    ORDER BY num_customers DESC
    LIMIT 4;
    """,
    conn,
)
print("=== Step 6: Employees with high avg customer credit limit ===")
print(df_credit, "\n")

# Step 7 – Products ranked by total units sold (numorders + totalunits)
df_product_sold = pd.read_sql(
    """
    SELECT p.productName,
           COUNT(od.orderNumber)      AS numorders,
           SUM(od.quantityOrdered)    AS totalunits
    FROM products p
    JOIN orderdetails od ON p.productCode = od.productCode
    GROUP BY p.productCode
    ORDER BY totalunits DESC;
    """,
    conn,
)
print("=== Step 7: Products by total units sold ===")
print(df_product_sold, "\n")


# ---------------------------------------------------------------------------
# PART 5: Multiple Joins
# ---------------------------------------------------------------------------

# Step 8 – Product name, code, and number of unique customers who ordered it
df_total_customers = pd.read_sql(
    """
    SELECT p.productName,
           p.productCode,
           COUNT(DISTINCT o.customerNumber) AS numpurchasers
    FROM products p
    JOIN orderdetails od ON p.productCode = od.productCode
    JOIN orders      o  ON od.orderNumber = o.orderNumber
    GROUP BY p.productCode
    ORDER BY numpurchasers DESC;
    """,
    conn,
)
print("=== Step 8: Products by number of unique purchasers ===")
print(df_total_customers, "\n")

# Step 9 – Number of customers per office (office code, city, n_customers)
df_customers = pd.read_sql(
    """
    SELECT o.officeCode, o.city, COUNT(c.customerNumber) AS n_customers
    FROM offices  o
    JOIN employees e ON o.officeCode        = e.officeCode
    JOIN customers c ON e.employeeNumber    = c.salesRepEmployeeNumber
    GROUP BY o.officeCode
    ORDER BY n_customers DESC;
    """,
    conn,
)
print("=== Step 9: Customers per office ===")
print(df_customers, "\n")


# ---------------------------------------------------------------------------
# PART 6: Subquery
# ---------------------------------------------------------------------------

# Step 10 – Employees who sold products ordered by fewer than 20 customers.
#            Subquery first identifies underperforming product codes, then
#            the outer query walks orders → employees → offices for context.
df_underperform_emps = pd.read_sql(
    """
    SELECT DISTINCT e.employeeNumber, e.firstName, e.lastName,
                    o.city, o.officeCode
    FROM employees e
    JOIN offices     o   ON e.officeCode      = o.officeCode
    JOIN customers   c   ON e.employeeNumber  = c.salesRepEmployeeNumber
    JOIN orders      ord ON c.customerNumber  = ord.customerNumber
    JOIN orderdetails od ON ord.orderNumber   = od.orderNumber
    WHERE od.productCode IN (
        -- Products ordered by fewer than 20 distinct customers
        SELECT p.productCode
        FROM products p
        JOIN orderdetails od2 ON p.productCode   = od2.productCode
        JOIN orders       o2  ON od2.orderNumber  = o2.orderNumber
        GROUP BY p.productCode
        HAVING COUNT(DISTINCT o2.customerNumber) < 20
    );
    """,
    conn,
)
print("=== Step 10: Employees who sold underperforming products ===")
print(df_underperform_emps, "\n")


# ---------------------------------------------------------------------------
# Close the connection
# ---------------------------------------------------------------------------
conn.close()
