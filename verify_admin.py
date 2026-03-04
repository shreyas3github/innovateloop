
import requests
import json
import sys

BASE_URL = 'http://localhost:8000/api'

def print_step(msg):
    print(f"\n{'='*50}\n{msg}\n{'='*50}")

def verify_response(response, expected_status=200):
    if response.status_code != expected_status:
        print(f"FAILED: Expected {expected_status}, got {response.status_code}")
        print(response.text)
        sys.exit(1)
    return response.json()

# 1. Register Admin
print_step("1. Registering Admin User")
admin_data = {
    "username": "verify_admin",
    "email": "admin@verify.com",
    "password": "verify_password123",
    "role": "admin",
    "first_name": "Verify",
    "last_name": "Admin"
}
# Try login first in case user exists
login_resp = requests.post(f"{BASE_URL}/auth/login/", json={
    "username": admin_data["username"],
    "password": admin_data["password"]
})

if login_resp.status_code == 200:
    print("Admin already exists, logging in...")
    auth_data = login_resp.json()
else:
    print("Creating new admin...")
    reg_resp = requests.post(f"{BASE_URL}/auth/register/", json=admin_data)
    if reg_resp.status_code == 201:
        auth_data = reg_resp.json()
    else:
        # Maybe username taken but password wrong?
        print("Registration failed, trying random suffix...")
        import random
        admin_data["username"] += f"_{random.randint(100,999)}"
        admin_data["email"] = f"admin_{random.randint(100,999)}@verify.com"
        reg_resp = requests.post(f"{BASE_URL}/auth/register/", json=admin_data)
        auth_data = verify_response(reg_resp, 201)

token = auth_data['access']
headers = {'Authorization': f'Bearer {token}'}
print(f"Logged in as Admin: {auth_data['user']['username']}")

# 2. Register a User to Block
print_step("2. Registering Victim User")
victim_data = {
    "username": "victim_user",
    "email": "victim@test.com",
    "password": "victim_password",
    "role": "jobseeker"
}
r = requests.post(f"{BASE_URL}/auth/register/", json=victim_data)
if r.status_code == 201:
    victim = r.json()['user']
else:
    # Login to get ID
    r = requests.post(f"{BASE_URL}/auth/login/", json={"username":victim_data["username"], "password":victim_data["password"]})
    victim = r.json()['user']

print(f"Victim User ID: {victim['id']}")

# 3. Fetch Initial Activity Log
print_step("3. Fetching Initial Activity Log")
r = requests.get(f"{BASE_URL}/admin/actions/", headers=headers)
actions = verify_response(r)
initial_count = len(actions)
print(f"Initial actions count: {initial_count}")

# 4. Block User
print_step("4. Blocking User")
block_data = {
    "user_id": victim['id'],
    "reason": "Verification Script Block"
}
r = requests.post(f"{BASE_URL}/admin/users/block/", json=block_data, headers=headers)
verify_response(r)
print("User blocked successfully")

# 5. Fetch Activity Log Again
print_step("5. Verifying Block Action in Log")
r = requests.get(f"{BASE_URL}/admin/actions/", headers=headers)
actions = verify_response(r)
print(f"New actions count: {len(actions)}")

found_block = False
for action in actions:
    if action['action_type'] == 'blocked' and action['target_user']['id'] == victim['id']:
        found_block = True
        print(f"FOUND BLOCK ACTION: {action}")
        break

if not found_block:
    print("FAILED: Block action not found in logs!")
    sys.exit(1)

# 6. Unblock User (Cleanup)
print_step("6. Unblocking User")
r = requests.post(f"{BASE_URL}/admin/users/block/", json={"user_id": victim['id'], "reason": "Cleanup"}, headers=headers)
verify_response(r)
print("User unblocked successfully")

# 7. Fetch Activity Log Final
print_step("7. Verifying Unblock Action in Log")
r = requests.get(f"{BASE_URL}/admin/actions/", headers=headers)
actions = verify_response(r)
found_unblock = False
for action in actions:
    if action['action_type'] == 'unblocked' and action['target_user']['id'] == victim['id']:
        found_unblock = True
        print(f"FOUND UNBLOCK ACTION: {action}")
        break

if found_unblock:
    print("\nSUCCESS: Admin Dashboard Actions Verified!")
else:
    print("FAILED: Unblock action not found")
    sys.exit(1)

