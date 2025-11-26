CREATE DATABASE empresa;
USE empresa;

CREATE TABLE empleados (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(100),
  cargo VARCHAR(100)
);

INSERT INTO empleados(nombre, cargo) VALUES
("Carlos Soto", "Administrador"),
("Ana Ruiz", "Diseñadora"),
("Pedro Castro", "Desarrollador");
