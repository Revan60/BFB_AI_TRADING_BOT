from database.db import init_database, run_crash_recovery


def create_tables():
    """
    Verilənlər bazasını inisializasiya edir və qəza sonrası bərpanı (Crash Recovery) icra edir.
    """
    init_database()
    recovery_info = run_crash_recovery()
    print("Verilənlər bazası və bütün cədvəllər hazırdır.")
    print(recovery_info["message"])


if __name__ == "__main__":
    create_tables()
