import os, tempfile, pytest, db

@pytest.fixture
def path():
    p = os.path.join(tempfile.mkdtemp(), "t.db"); db.init_db(p); return p

def test_TC1_student_login_positive(path):
    assert db.login("FA23-BSE-129", "student123", path)["role"] == "student"

def test_TC2_submit_complaint_positive(path):
    uid = db.login("FA23-BSE-129", "student123", path)["user_id"]
    cid = db.submit_complaint(uid, "Internet", "WiFi down", "No signal in lab", "Lab 2", "High", path)
    assert cid == 1 and db.my_complaints(uid, path)[0]["status"] == "Pending"

def test_TC3_admin_updates_status_positive(path):
    uid = db.login("FA23-BSE-129", "student123", path)["user_id"]
    cid = db.submit_complaint(uid, "Furniture", "Broken chair", "Chair leg broken", "Room 5", path=path)
    db.update_status(cid, "Resolved", "Replaced", path)
    assert db.all_complaints(path=path)[0]["status"] == "Resolved" and len(db.status_history(cid, path)) == 2

def test_TC4_summary_positive(path):
    uid = db.login("FA23-BSE-129", "student123", path)["user_id"]
    a = db.submit_complaint(uid, "Electricity", "No power", "Lights off", "B1", path=path)
    db.submit_complaint(uid, "Classroom", "Dirty board", "Board unclean", "C2", path=path)
    db.update_status(a, "Resolved", path=path)
    s = db.summary(path); assert s["total"] == 2 and s["resolution_rate"] == 50.0

def test_TC5_empty_complaint_negative(path):
    uid = db.login("FA23-BSE-129", "student123", path)["user_id"]
    with pytest.raises(ValueError): db.submit_complaint(uid, "Internet", "", "x", "y", path=path)

def test_TC6_wrong_password_negative(path):
    assert db.login("FA23-BSE-129", "wrong", path) is None

def test_TC7_invalid_status_negative(path):
    with pytest.raises(ValueError): db.update_status(1, "Closed", path=path)
