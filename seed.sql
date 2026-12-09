USE finance_lab;

INSERT INTO utilisateurs (login, mot_de_passe, role) VALUES
 ('admin',   'admin123',  'admin'),
 ('marie',   'marie2024', 'gestionnaire'),
 ('lucas',   'azerty',    'lecteur');

INSERT INTO clients (nom, prenom, email, telephone) VALUES
 ('Martin',  'Sophie',  'sophie.martin@exemple.fr',  '0600000001'),
 ('Bernard', 'Karim',   'karim.bernard@exemple.fr',  '0600000002'),
 ('Dubois',  'Léa',     'lea.dubois@exemple.fr',     '0600000003'),
 ('Petit',   'Hugo',    'hugo.petit@exemple.fr',     '0600000004'),
 ('Moreau',  'Inès',    'ines.moreau@exemple.fr',    '0600000005');

INSERT INTO comptes (client_id, iban, solde) VALUES
 (1, 'FR7612345000010000000000101', 2500.00),
 (1, 'FR7612345000010000000000102',  800.50),
 (2, 'FR7612345000010000000000201', 15000.00),
 (3, 'FR7612345000010000000000301',  120.00),
 (4, 'FR7612345000010000000000401', 4300.75),
 (5, 'FR7612345000010000000000501', 9800.00);

INSERT INTO transactions (compte_id, montant, libelle) VALUES
 (1,  1200.00, 'Salaire'),
 (1,  -45.90,  'Courses'),
 (1,  -600.00, 'Loyer'),
 (2,   200.00, 'Épargne'),
 (3,  5000.00, 'Virement reçu'),
 (3, -1200.00, 'Achat matériel'),
 (4,   -30.00, 'Abonnement'),
 (5,   900.00, 'Remboursement'),
 (5,  -150.25, 'Restaurant'),
 (6,  3000.00, 'Prime'),
 (6,  -500.00, 'Voyage');
