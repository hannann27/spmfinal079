BEGIN TRANSACTION;
CREATE TABLE categories(
        category_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL);
INSERT INTO "categories" VALUES(1,'Classroom');
INSERT INTO "categories" VALUES(2,'Laboratory');
INSERT INTO "categories" VALUES(3,'Furniture');
INSERT INTO "categories" VALUES(4,'Electricity');
INSERT INTO "categories" VALUES(5,'Internet');
CREATE TABLE complaints(
        complaint_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL REFERENCES users(user_id),
        category_id INTEGER NOT NULL REFERENCES categories(category_id),
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        location TEXT NOT NULL,
        priority TEXT NOT NULL DEFAULT 'Medium',
        status TEXT NOT NULL DEFAULT 'Pending',
        created_at TEXT NOT NULL);
INSERT INTO "complaints" VALUES(1,2,5,'WiFi not working','No WiFi signal in the computer lab','CS Lab 2, Block B','High','In Progress','2026-12-20 15:15:41');
INSERT INTO "complaints" VALUES(2,3,4,'Lights flickering','Tube lights flicker during lectures','Room C-12','Medium','Resolved','2026-12-20 15:15:41');
INSERT INTO "complaints" VALUES(3,2,3,'Broken chairs','Three chairs have broken legs','Room A-04','Low','Resolved','2026-12-20 15:15:41');
INSERT INTO "complaints" VALUES(4,3,2,'Projector faulty','Projector shows no display','Lab 1','High','In Progress','2026-12-20 15:15:41');
INSERT INTO "complaints" VALUES(5,4,1,'AC not cooling','Air conditioner not working','Room B-07','Medium','Pending','2026-12-20 15:15:41');
INSERT INTO "complaints" VALUES(6,2,5,'Slow LAN','LAN ports very slow','Lab 3','Medium','Pending','2026-12-20 15:15:41');
CREATE TABLE status_log(
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        complaint_id INTEGER NOT NULL REFERENCES complaints(complaint_id),
        old_status TEXT, new_status TEXT NOT NULL,
        remarks TEXT, changed_at TEXT NOT NULL);
INSERT INTO "status_log" VALUES(1,1,NULL,'Pending','Complaint submitted','2026-12-20 15:15:41');
INSERT INTO "status_log" VALUES(2,2,NULL,'Pending','Complaint submitted','2026-12-20 15:15:41');
INSERT INTO "status_log" VALUES(3,3,NULL,'Pending','Complaint submitted','2026-12-20 15:15:41');
INSERT INTO "status_log" VALUES(4,4,NULL,'Pending','Complaint submitted','2026-12-20 15:15:41');
INSERT INTO "status_log" VALUES(5,5,NULL,'Pending','Complaint submitted','2026-12-20 15:15:41');
INSERT INTO "status_log" VALUES(6,6,NULL,'Pending','Complaint submitted','2026-12-20 15:15:41');
INSERT INTO "status_log" VALUES(7,1,'Pending','In Progress','Technician assigned','2026-12-20 15:15:41');
INSERT INTO "status_log" VALUES(8,2,'Pending','Resolved','Tube lights replaced','2026-12-20 15:15:41');
INSERT INTO "status_log" VALUES(9,4,'Pending','In Progress','Vendor called','2026-12-20 15:15:41');
INSERT INTO "status_log" VALUES(10,3,'Pending','Resolved','Chairs replaced','2026-12-20 15:15:41');
CREATE TABLE users(
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        reg_no TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('student','admin')));
INSERT INTO "users" VALUES(1,'admin','Maintenance Admin','240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9','admin');
INSERT INTO "users" VALUES(2,'FA23-BSE-129','Ahmad Hussain','703b0a3d6ad75b649a28adde7d83c6251da457549263bc7ff45ec709b0a8448b','student');
INSERT INTO "users" VALUES(3,'FA23-BSE-101','Ali Raza','d7f7993afc102db74cc10641e41b3c20cc9b7542c589cc2ed46bfa62c70c70ce','student');
INSERT INTO "users" VALUES(4,'FA23-BSE-115','Sara Khan','f62a37d5218dcf3d4ee5c4f8aa716dec8f0f2107e2d1b48e7ebbecbd48abba96','student');
DELETE FROM "sqlite_sequence";
INSERT INTO "sqlite_sequence" VALUES('categories',140);
INSERT INTO "sqlite_sequence" VALUES('users',58);
INSERT INTO "sqlite_sequence" VALUES('complaints',6);
INSERT INTO "sqlite_sequence" VALUES('status_log',10);
COMMIT;