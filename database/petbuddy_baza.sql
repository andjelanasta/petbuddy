-- =============================================================================
--  PetBuddy — SI3PSI, Tim A²
--  Autor: Nastasijević Anđela, 2021/0599
--  petbuddy_baza.sql — struktura i podaci relacione baze PetBuddy (MySQL).
--  Šema prati dokument „Specifikacija baze podataka“ (Tim A²).
--
--  Redosled pokretanja (kao na vežbama — baza se pravi u MySQL Workbench-u):
--    1) mysql < petbuddy_baza.sql        (kreira 8 tabela domena + podatke)
--    2) python manage.py migrate         (Django tabele: auth, sessions, admin)
--    3) python manage.py napuni_bazu      (kreira login naloge i puni KORISNIK.user_id)
--    4) python manage.py runserver
--  Domenski modeli su u aplikaciji označeni sa `managed = False` (inspectdb).
-- =============================================================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP DATABASE IF EXISTS petbuddy;
CREATE DATABASE petbuddy CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE petbuddy;

-- ---------------------------------------------------------------- KORISNIK
CREATE TABLE KORISNIK (
    korisnik_id         INT AUTO_INCREMENT PRIMARY KEY,
    -- user_id: veza ka Django tabeli auth_user (autentifikaciju obavlja Django).
    -- Popunjava je komanda `python manage.py napuni_bazu`.
    user_id             INT NULL,
    ime                 VARCHAR(50)  NOT NULL,
    prezime             VARCHAR(50)  NOT NULL,
    email               VARCHAR(100) NOT NULL UNIQUE,
    telefon             VARCHAR(20),
    uloga               ENUM('vlasnik','cuvar','moderator','administrator') NOT NULL DEFAULT 'vlasnik',
    status              ENUM('aktivan','blokiran','obrisan') NOT NULL DEFAULT 'aktivan',
    datum_registracije  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX IDX_Korisnik_uloga (uloga)
) ENGINE=InnoDB;

-- ----------------------------------------------------------- PROFIL_CUVARA
CREATE TABLE PROFIL_CUVARA (
    profil_id       INT AUTO_INCREMENT PRIMARY KEY,
    korisnik_id     INT NOT NULL UNIQUE,
    grad            VARCHAR(100) NOT NULL,
    opstina         VARCHAR(100),
    opis            TEXT,
    cena_po_danu    DECIMAL(8,2),
    iskustvo_god    SMALLINT,
    posebne_potrebe TINYINT(1) NOT NULL DEFAULT 0,
    dostupan        TINYINT(1) NOT NULL DEFAULT 1,
    CONSTRAINT FK_Profil_Korisnik FOREIGN KEY (korisnik_id)
        REFERENCES KORISNIK(korisnik_id) ON DELETE CASCADE ON UPDATE CASCADE,
    INDEX IDX_ProfilCuvara_grad (grad)
) ENGINE=InnoDB;

-- --------------------------------------------------------------------- PAS
CREATE TABLE PAS (
    pas_id          INT AUTO_INCREMENT PRIMARY KEY,
    vlasnik_id      INT NOT NULL,
    ime             VARCHAR(50) NOT NULL,
    rasa            VARCHAR(100),
    starost_god     SMALLINT,
    posebne_potrebe TEXT,
    napomena        TEXT,
    CONSTRAINT FK_Pas_Vlasnik FOREIGN KEY (vlasnik_id)
        REFERENCES KORISNIK(korisnik_id) ON DELETE CASCADE ON UPDATE CASCADE,
    INDEX IDX_Pas_vlasnik (vlasnik_id)
) ENGINE=InnoDB;

-- --------------------------------------------------------- ZAHTEV_ZA_CUVANJE
CREATE TABLE ZAHTEV_ZA_CUVANJE (
    zahtev_id        INT AUTO_INCREMENT PRIMARY KEY,
    vlasnik_id       INT NOT NULL,
    cuvar_id         INT NOT NULL,
    pas_id           INT NOT NULL,
    datum_od         DATE NOT NULL,
    datum_do         DATE NOT NULL,
    status           ENUM('na_cekanju','prihvacen','odbijen') NOT NULL DEFAULT 'na_cekanju',
    napomena         TEXT,
    datum_kreiranja  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    datum_azuriranja DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT FK_Zahtev_Vlasnik FOREIGN KEY (vlasnik_id)
        REFERENCES KORISNIK(korisnik_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT FK_Zahtev_Cuvar FOREIGN KEY (cuvar_id)
        REFERENCES KORISNIK(korisnik_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT FK_Zahtev_Pas FOREIGN KEY (pas_id)
        REFERENCES PAS(pas_id) ON DELETE CASCADE ON UPDATE CASCADE,
    INDEX IDX_Zahtev_vlasnik (vlasnik_id),
    INDEX IDX_Zahtev_cuvar (cuvar_id),
    INDEX IDX_Zahtev_status (status)
) ENGINE=InnoDB;

-- --------------------------------------------------------------- AKTIVNOST
CREATE TABLE AKTIVNOST (
    aktivnost_id INT AUTO_INCREMENT PRIMARY KEY,
    zahtev_id    INT NOT NULL,
    tip          ENUM('setnja','hranjenje','kupanje','veterinar','igra','ostalo') NOT NULL,
    datum_vreme  DATETIME NOT NULL,
    opis         TEXT,
    datum_unosa  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT FK_Aktivnost_Zahtev FOREIGN KEY (zahtev_id)
        REFERENCES ZAHTEV_ZA_CUVANJE(zahtev_id) ON DELETE CASCADE ON UPDATE CASCADE,
    INDEX IDX_Aktivnost_zahtev (zahtev_id)
) ENGINE=InnoDB;

-- --------------------------------------------------------- OCENA_I_KOMENTAR
CREATE TABLE OCENA_I_KOMENTAR (
    ocena_id        INT AUTO_INCREMENT PRIMARY KEY,
    zahtev_id       INT NOT NULL UNIQUE,
    vlasnik_id      INT NOT NULL,
    cuvar_id        INT NOT NULL,
    ocena           TINYINT NOT NULL,
    komentar        TEXT,
    datum_kreiranja DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT FK_Ocena_Zahtev FOREIGN KEY (zahtev_id)
        REFERENCES ZAHTEV_ZA_CUVANJE(zahtev_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT FK_Ocena_Vlasnik FOREIGN KEY (vlasnik_id)
        REFERENCES KORISNIK(korisnik_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT FK_Ocena_Cuvar FOREIGN KEY (cuvar_id)
        REFERENCES KORISNIK(korisnik_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT CHK_Ocena CHECK (ocena BETWEEN 1 AND 5)
) ENGINE=InnoDB;

-- --------------------------------------------------------- PRIJAVA_SADRZAJA
CREATE TABLE PRIJAVA_SADRZAJA (
    prijava_id    INT AUTO_INCREMENT PRIMARY KEY,
    podnosilac_id INT NOT NULL,
    ocena_id      INT NOT NULL,
    razlog        VARCHAR(255) NOT NULL,
    opis          TEXT,
    status        ENUM('na_cekanju','razmatrana','uklonjena','odbijena') NOT NULL DEFAULT 'na_cekanju',
    datum_prijave DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    moderator_id  INT NULL,
    datum_obrade  DATETIME NULL,
    CONSTRAINT FK_Prijava_Podnosilac FOREIGN KEY (podnosilac_id)
        REFERENCES KORISNIK(korisnik_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT FK_Prijava_Ocena FOREIGN KEY (ocena_id)
        REFERENCES OCENA_I_KOMENTAR(ocena_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT FK_Prijava_Moderator FOREIGN KEY (moderator_id)
        REFERENCES KORISNIK(korisnik_id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ------------------------------------------------------------- NOTIFIKACIJA
CREATE TABLE NOTIFIKACIJA (
    notifikacija_id INT AUTO_INCREMENT PRIMARY KEY,
    primalac_id     INT NOT NULL,
    tip             ENUM('nova_aktivnost','zahtev_prihvacen','zahtev_odbijen',
                         'nova_ocena','novi_zahtev','prijava_obradjena') NOT NULL,
    poruka          TEXT NOT NULL,
    procitana       TINYINT(1) NOT NULL DEFAULT 0,
    datum_slanja    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT FK_Notif_Primalac FOREIGN KEY (primalac_id)
        REFERENCES KORISNIK(korisnik_id) ON DELETE CASCADE ON UPDATE CASCADE,
    INDEX IDX_Notif_primalac (primalac_id)
) ENGINE=InnoDB;

-- =============================================================================
--  PODACI
-- =============================================================================

-- KORISNIK
INSERT INTO KORISNIK (korisnik_id, user_id, ime, prezime, email, telefon, uloga, status, datum_registracije) VALUES (1, NULL, 'Ana', 'Administratorska', 'admin@petbuddy.rs', '060/000-0000', 'administrator', 'aktivan', '2026-07-12 17:37:47');
INSERT INTO KORISNIK (korisnik_id, user_id, ime, prezime, email, telefon, uloga, status, datum_registracije) VALUES (2, NULL, 'Marko', 'Moderatorović', 'moderator@petbuddy.rs', '060/000-0000', 'moderator', 'aktivan', '2026-07-12 17:37:47');
INSERT INTO KORISNIK (korisnik_id, user_id, ime, prezime, email, telefon, uloga, status, datum_registracije) VALUES (3, NULL, 'Milan', 'Petrović', 'milan@primer.com', '060/000-0000', 'vlasnik', 'aktivan', '2026-07-12 17:37:47');
INSERT INTO KORISNIK (korisnik_id, user_id, ime, prezime, email, telefon, uloga, status, datum_registracije) VALUES (4, NULL, 'Jovana', 'Ilić', 'jovana@primer.com', '060/000-0000', 'vlasnik', 'aktivan', '2026-07-12 17:37:47');
INSERT INTO KORISNIK (korisnik_id, user_id, ime, prezime, email, telefon, uloga, status, datum_registracije) VALUES (5, NULL, 'Stefan', 'Nikolić', 'stefan@primer.com', '060/000-0000', 'vlasnik', 'aktivan', '2026-07-12 17:37:47');
INSERT INTO KORISNIK (korisnik_id, user_id, ime, prezime, email, telefon, uloga, status, datum_registracije) VALUES (6, NULL, 'Nikola', 'Jovanović', 'nikola@primer.com', '060/000-0000', 'cuvar', 'aktivan', '2026-07-12 17:37:47');
INSERT INTO KORISNIK (korisnik_id, user_id, ime, prezime, email, telefon, uloga, status, datum_registracije) VALUES (7, NULL, 'Mina', 'Kostić', 'mina@primer.com', '060/000-0000', 'cuvar', 'aktivan', '2026-07-12 17:37:47');
INSERT INTO KORISNIK (korisnik_id, user_id, ime, prezime, email, telefon, uloga, status, datum_registracije) VALUES (8, NULL, 'Petar', 'Marković', 'petar@primer.com', '060/000-0000', 'cuvar', 'aktivan', '2026-07-12 17:37:47');
INSERT INTO KORISNIK (korisnik_id, user_id, ime, prezime, email, telefon, uloga, status, datum_registracije) VALUES (9, NULL, 'Teodora', 'Simić', 'teodora@primer.com', '060/000-0000', 'cuvar', 'aktivan', '2026-07-12 17:37:47');
INSERT INTO KORISNIK (korisnik_id, user_id, ime, prezime, email, telefon, uloga, status, datum_registracije) VALUES (10, NULL, 'Test', 'Testic', 'testni@primer.com', '060', 'cuvar', 'aktivan', '2026-07-12 17:37:51');

-- PROFIL_CUVARA
INSERT INTO PROFIL_CUVARA (profil_id, korisnik_id, grad, opstina, opis, cena_po_danu, iskustvo_god, posebne_potrebe, dostupan) VALUES (1, 6, 'Beograd', 'Vračar', 'Ljubitelj pasa sa petogodišnjim iskustvom. Živim u kući sa dvorištem.', '1500.00', 5, 0, 1);
INSERT INTO PROFIL_CUVARA (profil_id, korisnik_id, grad, opstina, opis, cena_po_danu, iskustvo_god, posebne_potrebe, dostupan) VALUES (2, 7, 'Beograd', 'Novi Beograd', 'Studentkinja veterine, brižna i pouzdana. Radim i sa psima sa posebnim potrebama.', '1200.00', 3, 1, 1);
INSERT INTO PROFIL_CUVARA (profil_id, korisnik_id, grad, opstina, opis, cena_po_danu, iskustvo_god, posebne_potrebe, dostupan) VALUES (3, 8, 'Novi Sad', 'Liman', 'Aktivan čuvar, duge šetnje i igra u parku.', '1000.00', 2, 0, 1);
INSERT INTO PROFIL_CUVARA (profil_id, korisnik_id, grad, opstina, opis, cena_po_danu, iskustvo_god, posebne_potrebe, dostupan) VALUES (4, 9, 'Beograd', 'Zvezdara', 'Iskusan čuvar, prioritet stariji psi i psi sa posebnim potrebama.', '1800.00', 7, 1, 0);
INSERT INTO PROFIL_CUVARA (profil_id, korisnik_id, grad, opstina, opis, cena_po_danu, iskustvo_god, posebne_potrebe, dostupan) VALUES (5, 10, '', NULL, NULL, NULL, NULL, 0, 1);

-- PAS
INSERT INTO PAS (pas_id, vlasnik_id, ime, rasa, starost_god, posebne_potrebe, napomena) VALUES (1, 3, 'Reks', 'Nemački ovčar', 4, '', '');
INSERT INTO PAS (pas_id, vlasnik_id, ime, rasa, starost_god, posebne_potrebe, napomena) VALUES (2, 4, 'Bela', 'Mešanac', 6, 'Alergija na piletinu', '');
INSERT INTO PAS (pas_id, vlasnik_id, ime, rasa, starost_god, posebne_potrebe, napomena) VALUES (3, 4, 'Lea', 'Zlatni retriver', 2, '', '');

-- ZAHTEV_ZA_CUVANJE
INSERT INTO ZAHTEV_ZA_CUVANJE (zahtev_id, vlasnik_id, cuvar_id, pas_id, datum_od, datum_do, status, napomena, datum_kreiranja, datum_azuriranja) VALUES (1, 3, 6, 1, '2026-07-15', '2026-07-19', 'prihvacen', 'Reks voli duge šetnje ujutru.', '2026-07-12 17:37:47', '2026-07-12 17:37:47');
INSERT INTO ZAHTEV_ZA_CUVANJE (zahtev_id, vlasnik_id, cuvar_id, pas_id, datum_od, datum_do, status, napomena, datum_kreiranja, datum_azuriranja) VALUES (2, 4, 7, 3, '2026-07-13', '2026-07-14', 'prihvacen', '', '2026-07-12 17:37:47', '2026-07-12 17:37:50');
INSERT INTO ZAHTEV_ZA_CUVANJE (zahtev_id, vlasnik_id, cuvar_id, pas_id, datum_od, datum_do, status, napomena, datum_kreiranja, datum_azuriranja) VALUES (3, 3, 7, 1, '2026-06-22', '2026-06-27', 'prihvacen', '', '2026-07-12 17:37:47', '2026-07-12 17:37:47');

-- AKTIVNOST
INSERT INTO AKTIVNOST (aktivnost_id, zahtev_id, tip, datum_vreme, opis, datum_unosa) VALUES (1, 1, 'setnja', '2026-07-12 17:37:47', 'Jutarnja šetnja, 45 min.', '2026-07-12 17:37:47');
INSERT INTO AKTIVNOST (aktivnost_id, zahtev_id, tip, datum_vreme, opis, datum_unosa) VALUES (2, 1, 'hranjenje', '2026-07-12 17:37:47', 'Obrok u 13h.', '2026-07-12 17:37:47');

-- OCENA_I_KOMENTAR
INSERT INTO OCENA_I_KOMENTAR (ocena_id, zahtev_id, vlasnik_id, cuvar_id, ocena, komentar, datum_kreiranja) VALUES (1, 3, 3, 7, 5, 'Odlična komunikacija, Reks je bio presrećan!', '2026-07-12 17:37:47');

-- NOTIFIKACIJA
INSERT INTO NOTIFIKACIJA (notifikacija_id, primalac_id, tip, poruka, procitana, datum_slanja) VALUES (2, 4, 'zahtev_prihvacen', 'Čuvar Mina Kostić je prihvatio vaš zahtev.', 0, '2026-07-12 17:37:50');
INSERT INTO NOTIFIKACIJA (notifikacija_id, primalac_id, tip, poruka, procitana, datum_slanja) VALUES (1, 7, 'novi_zahtev', 'Jovana Ilić vam je poslala zahtev za čuvanje psa „Lea“.', 0, '2026-07-12 17:37:47');

SET FOREIGN_KEY_CHECKS = 1;
