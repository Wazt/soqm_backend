# Test-user dataset for populating a hosted (VPS) soqm_backend instance.
# Consumed by seed_test_users.py (repo root). This file is data-only.
#
# The first 7 accounts intentionally match the demo accounts shown on the
# frontend's login screen (soqm_frontend src/lib/demo.js), so the deployed
# UI works identically whether it runs in demo mode or against this backend.

TEST_USERS_PASSWORD = "demo1234"

# role must be one of src/core/roles.py:
# SUPER_ADMIN, ADMIN, MANAGER, REVIEWER, OPERATOR, QUALITY_CHAMPION, VIEWER
TEST_USERS = [
    # Canonical one-account-per-role set (mirrors the frontend demo chips)
    {"first_name": "Abdelatif", "last_name": "Aitouche", "email": "superadmin@gt.dz", "role": "SUPER_ADMIN", "is_active": True},
    {"first_name": "Sara", "last_name": "Benali", "email": "admin@gt.dz", "role": "ADMIN", "is_active": True},
    {"first_name": "Karim", "last_name": "Haddad", "email": "manager@gt.dz", "role": "MANAGER", "is_active": True},
    {"first_name": "Amina", "last_name": "Bouchareb", "email": "reviewer@gt.dz", "role": "REVIEWER", "is_active": True},
    {"first_name": "Yacine", "last_name": "Merbah", "email": "operator@gt.dz", "role": "OPERATOR", "is_active": True},
    {"first_name": "Lina", "last_name": "Cherif", "email": "champion@gt.dz", "role": "QUALITY_CHAMPION", "is_active": True},
    {"first_name": "Mehdi", "last_name": "Saadi", "email": "viewer@gt.dz", "role": "VIEWER", "is_active": True},

    # Additional realistic staff for volume / list screens
    {"first_name": "Nadia", "last_name": "Belkacem", "email": "n.belkacem@gt.dz", "role": "MANAGER", "is_active": True},
    {"first_name": "Sofiane", "last_name": "Ait Ahmed", "email": "s.aitahmed@gt.dz", "role": "REVIEWER", "is_active": True},
    {"first_name": "Imene", "last_name": "Guerroudj", "email": "i.guerroudj@gt.dz", "role": "OPERATOR", "is_active": True},
    {"first_name": "Walid", "last_name": "Benmokhtar", "email": "w.benmokhtar@gt.dz", "role": "OPERATOR", "is_active": True},
    {"first_name": "Yasmine", "last_name": "Taleb", "email": "y.taleb@gt.dz", "role": "QUALITY_CHAMPION", "is_active": True},
    {"first_name": "Omar", "last_name": "Zerhouni", "email": "o.zerhouni@gt.dz", "role": "VIEWER", "is_active": True},
    {"first_name": "Celia", "last_name": "Hamadi", "email": "c.hamadi@gt.dz", "role": "REVIEWER", "is_active": True},
    # Inactive account — login must fail with 403 Invalid Credentials,
    # exactly like a wrong password (backend treats both identically)
    {"first_name": "Rachid", "last_name": "Mansouri", "email": "r.mansouri@gt.dz", "role": "OPERATOR", "is_active": False},
]
