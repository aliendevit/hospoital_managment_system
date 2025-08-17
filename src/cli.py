from getpass import getpass
from typing import Optional
from .db import DB
from .auth import Auth
from .services import Services, ServiceError
from . import reports


db = DB()
svc = Services(db)
au = Auth(db)


def prompt_int(msg: str) -> int:
    while True:
        try:
            return int(input(msg).strip())
        except Exception:
            print("Enter a valid integer.")


def admin_menu():
    while True:
        print("\n=== ADMIN MENU ===")
        print("1) Add Doctor")
        print("2) Edit Doctor")
        print("3) Delete Doctor")
        print("4) List Doctors")
        print("5) Search Doctors by Specialty")
        print("6) Set/Reset Doctor Password")
        print("7) Add Patient")
        print("8) Edit Patient")
        print("9) Delete Patient")
        print("10) List Patients")
        print("11) Search Patients by Disease")
        print("12) Assign Doctor to Patient")
        print("13) Export Reports (Excel & PDF)")
        print("0) Back")
        choice = input("Select: ").strip()

        try:
            if choice == '1':
                name = input("Name: ")
                email = input("Email: ")
                age = prompt_int("Age: ")
                phone = input("Phone: ")
                doctor_number = input("Doctor Number: ")
                specialty = input("Specialty: ")
                maxp = prompt_int("Max patients (default 100): ")
                did = svc.add_doctor(name=name, email=email, age=age, phone=phone,
                                     doctor_number=doctor_number, specialty=specialty, max_patients=maxp)
                print(f"Doctor created with id {did}.")
            elif choice == '2':
                did = prompt_int("Doctor ID to edit: ")
                print("Leave fields blank to keep current value.")
                fields = {}
                nv = input("Name: ").strip();
                if nv: fields['name'] = nv
                nv = input("Email: ").strip();
                if nv: fields['email'] = nv
                nv = input("Phone: ").strip();
                if nv: fields['phone'] = nv
                nv = input("Age: ").strip();
                if nv: fields['age'] = int(nv)
                nv = input("Doctor Number: ").strip();
                if nv: fields['doctor_number'] = nv
                nv = input("Specialty: ").strip();
                if nv: fields['specialty'] = nv
                nv = input("Max Patients: ").strip();
                if nv: fields['max_patients'] = int(nv)
                svc.edit_doctor(did, **fields)
                print("Doctor updated.")
            elif choice == '3':
                did = prompt_int("Doctor ID to delete: ")
                svc.delete_doctor(did)
                print("Doctor deleted.")
            elif choice == '4':
                for d in svc.list_doctors():
                    print(d)
            elif choice == '5':
                q = input("Specialty search text: ")
                for d in svc.search_doctors_by_specialty(q):
                    print(d)
            elif choice == '6':
                did = prompt_int("Doctor ID: ")
                pwd = getpass("New password: ")
                au.set_doctor_password(did, pwd)
                print("Password updated.")
            elif choice == '7':
                name = input("Name: ")
                email = input("Email: ")
                age = prompt_int("Age: ")
                phone = input("Phone: ")
                patient_number = input("Patient Number: ")
                disease = input("Disease: ")
                dsel = input("Assign Doctor ID (blank for none): ").strip()
                doctor_id = int(dsel) if dsel else None
                pid = svc.add_patient(name=name, email=email, age=age, phone=phone,
                                      patient_number=patient_number, disease=disease, doctor_id=doctor_id)
                print(f"Patient created with id {pid}.")
            elif choice == '8':
                pid = prompt_int("Patient ID to edit: ")
                print("Leave fields blank to keep current value.")
                fields = {}
                nv = input("Name: ").strip();
                if nv: fields['name'] = nv
                nv = input("Email: ").strip();
                if nv: fields['email'] = nv
                nv = input("Phone: ").strip();
                if nv: fields['phone'] = nv
                nv = input("Age: ").strip();
                if nv: fields['age'] = int(nv)
                nv = input("Patient Number: ").strip();
                if nv: fields['patient_number'] = nv
                nv = input("Disease: ").strip();
                if nv: fields['disease'] = nv
                nv = input("Doctor ID: ").strip();
                if nv: fields['doctor_id'] = int(nv)
                svc.edit_patient(pid, **fields)
                print("Patient updated.")
            elif choice == '9':
                pid = prompt_int("Patient ID to delete: ")
                svc.delete_patient(pid)
                print("Patient deleted.")
            elif choice == '10':
                for p in svc.list_patients():
                    print(p)
            elif choice == '11':
                q = input("Disease search text: ")
                for p in svc.search_patients_by_disease(q):
                    print(p)
            elif choice == '12':
                pid = prompt_int("Patient ID: ")
                did = prompt_int("Doctor ID: ")
                svc.assign_doctor_to_patient(pid, did)
                print("Assigned.")
            elif choice == '13':
                dlist = svc.list_doctors()
                plist = svc.list_patients()
                dx = reports.export_doctors_xlsx(dlist)
                px = reports.export_patients_xlsx(plist)
                dp = reports.export_doctors_pdf(dlist)
                pp = reports.export_patients_pdf(plist)
                print("Exported:")
                print("  ", dx)
                print("  ", px)
                print("  ", dp)
                print("  ", pp)
            elif choice == '0':
                break
            else:
                print("Invalid choice.")
        except ServiceError as e:
            print("Error:", e)
        except Exception as e:
            print("Unexpected error:", e)


def doctor_menu(doctor_id: int):
    row = db.get_doctor(doctor_id)
    print(f"\nWelcome Dr. {row['name']} ({row['specialty']})")
    while True:
        print("\n=== DOCTOR MENU ===")
        print("1) My Patients")
        print("2) Search My Patients by Disease")
        print("0) Logout")
        choice = input("Select: ").strip()
        if choice == '1':
            for p in (dict(r) for r in db.list_patients()):
                if p.get('doctor_id') == doctor_id:
                    print(p)
        elif choice == '2':
            q = input("Disease search text: ")
            for p in (dict(r) for r in db.search_patients_by_disease(q)):
                if p.get('doctor_id') == doctor_id:
                    print(p)
        elif choice == '0':
            break
        else:
            print("Invalid choice.")


def login_menu():
    print("\n=== LOGIN (Doctor) ===")
    email = input("Email: ")
    pwd = getpass("Password: ")
    ok, did = au.verify_doctor(email, pwd)
    if not ok:
        print("Login failed.")
        return
    doctor_menu(did)


def main():
    while True:
        print("\n==== HMS Home ====")
        print("1) Admin")
        print("2) Doctor Login")
        print("0) Exit")
        sel = input("Select: ").strip()
        if sel == '1':
            admin_menu()
        elif sel == '2':
            login_menu()
        elif sel == '0':
            print("Bye!")
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()