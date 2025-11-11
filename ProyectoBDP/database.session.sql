CREATE TABLE productos (
    id_producto INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(255) NOT NULL,
    tipo VARCHAR(100) NOT NULL, -- Ej: Notebook, Tablet, Celular
    marca VARCHAR(100) NOT NULL,
    precio VARCHAR(100) NOT NULL,
    stock INT NOT NULL DEFAULT 0
);

-- Tabla de Usuarios (para inicio de sesión y vendedores)
CREATE TABLE usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL, -- Almacenar siempre hashes, no contraseñas planas
    rol VARCHAR(50) NOT NULL DEFAULT 'cliente' -- Ej: 'cliente', 'vendedor', 'admin'
);

-- Inserta los productos que solicitaste
INSERT INTO productos(id_producto, nombre, tipo, marca, precio, stock) VALUES (
1, 'VICTUS 15-fa2010la', 'Notebook Gaming', 'HP', '$2.900.000', 3),
(2, '15-fd0258la ', 'Notebook', 'HP', '$1.900.000', 6),
(3, 'Mackbook Air', 'Notbook', 'Apple', '$1.400.000', 5),
(4, 'Mackbook Pro', 'Notbook', 'Apple', '$2.240.000', 7),
(5, 'Galaxy Book3', 'Notbook', 'Samsung', '$1.870.000', 3),
(6, 'Galaxy Book3 Pro 360', 'Notbook', 'Samsung', '$3.600.000', 4),
(7, 'Tablet Xiaomi Pad SE', 'Tablet', 'Xiaomi', '$550.000', 8),
(8, 'Tablet Redmi Pad Pro 6', 'Tablet', 'Xiaomi', '$690.000', 6),
(9, 'IPad', 'Tablet', 'Apple', '$490.000', 9),
(10, 'IPad Pro', 'Tablet','Apple', '$1.400.000', 8),
(11, 'Galaxy Tab S10', 'Tablet','Samsung', '$1.600.000', 5),
(12, 'Galaxy Tab A9+', 'Tablet', 'Samsung', '$450.000', 4),
(13, 'Edge 60 Pro', 'celular','Motorola', '$1.050.000', 7),
(14, 'Razr 60', 'celular','Motorola', '$1.000.000', 5),
(15, 'Galaxy S25 FE', 'celular','Samsung', '$1.600.000', 9),
(16, 'Galaxy A56', 'celular','Samsung', '$960.000', 5),
(17, 'Iphone 17 Pro', 'celular', 'Apple', '$1.430.000', '9'),
(18, 'Iphone 16', 'celular', 'Apple', '$900.000', 4);