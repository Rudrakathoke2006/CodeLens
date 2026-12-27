CREATE TABLE customers (
 id INTEGER PRIMARY KEY,
 name TEXT
);
CREATE TABLE accounts (
 id INTEGER PRIMARY KEY,
 customer_id INTEGER REFERENCES customers(id),
 currency VARCHAR(3)
);
CREATE TABLE transfers (
 id INTEGER PRIMARY KEY,
 account_id INTEGER NOT NULL,
 cents INTEGER,
 FOREIGN KEY (account_id) REFERENCES accounts(id)
);
