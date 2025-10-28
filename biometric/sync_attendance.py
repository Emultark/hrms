import pymssql

import frappe




SQL_SERVER = "103.74.65.81"

SQL_USER = "sa"

SQL_PASSWORD = "savior@123"

SQL_DATABASE = "savior"




def fetch_and_sync_checkins():

    conn = pymssql.connect(server=SQL_SERVER, user=SQL_USER, password=SQL_PASSWORD, database=SQL_DATABASE)

    cursor = conn.cursor(as_dict=True)




    cursor.execute("""

        SELECT TOP 500 CARDNO, OFFICEPUNCH, INOUT

        FROM TEMPDATA1

        ORDER BY OFFICEPUNCH DESC

    """)




    for row in cursor:

        card_no = str(row["CARDNO"]).zfill(4)

        punch_time = row["OFFICEPUNCH"]

        direction = "IN" if row["INOUT"] == "I" else "OUT"




        employee = frappe.db.get_value("Employee", {"attendance_device_id": card_no}, "name")

        if not employee:

            continue




        exists = frappe.db.exists("Employee Checkin", {

            "employee": employee,

            "time": punch_time

        })

        if exists:

            continue




        doc = frappe.get_doc({

            "doctype": "Employee Checkin",

            "employee": employee,

            "time": punch_time,

            "log_type": direction

        })

        doc.insert(ignore_permissions=True)

        frappe.db.commit()




    cursor.close()

    conn.close()

