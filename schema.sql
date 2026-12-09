-- Base "finance_lab" (MariaDB) - schéma de l'application
CREATE DATABASE IF NOT EXISTS finance_lab CHARACTER SET utf8mb4;
USE finance_lab;

CREATE TABLE utilisateurs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    login VARCHAR(50) NOT NULL UNIQUE,
    mot_de_passe VARCHAR(100) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'lecteur'
);

CREATE TABLE clients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(80) NOT NULL,
    prenom VARCHAR(80) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    telephone VARCHAR(20)
);

CREATE TABLE comptes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    client_id INT NOT NULL,
    iban VARCHAR(34) NOT NULL UNIQUE,
    solde DECIMAL(12,2) NOT NULL DEFAULT 0,
    FOREIGN KEY (client_id) REFERENCES clients(id)
);

CREATE TABLE transactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    compte_id INT NOT NULL,
    montant DECIMAL(12,2) NOT NULL,
    libelle VARCHAR(100),
    date_operation DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (compte_id) REFERENCES comptes(id)
);
