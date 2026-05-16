import requests, json

ANDROID_CLIENT_ID     = "3f69e56c7649492c8cc29f1af08a8a12"
ANDROID_CLIENT_SECRET = "b51ee9cb12234f50a69efa67ef53812e"

print("Open this URL in Chrome and paste the authorizationCode:")
print(f"https://www.epicgames.com/id/api/redirect?clientId={ANDROID_CLIENT_ID}&responseType=code\n")
code = input("authorizationCode: ").strip()

r = requests.post(
    "https://account-public-service-prod.ol.epicgames.com/account/api/oauth/token",
    auth=(ANDROID_CLIENT_ID, ANDROID_CLIENT_SECRET),
    data={"grant_type": "authorization_code", "code": code, "token_type": "eg1"}
)
d = r.json()
if "access_token" not in d:
    print("Error:", d)
    exit(1)

token      = d["access_token"]
account_id = d["account_id"]
print(f"Logged in as: {d.get('displayName')}")

r2 = requests.post(
    f"https://account-public-service-prod.ol.epicgames.com/account/api/public/account/{account_id}/deviceAuth",
    headers={"Authorization": f"Bearer {token}"}
)
da = r2.json()
print("device_auth response:", da)

if "deviceId" not in da:
    print("Error:", da)
    exit(1)

with open("device_auth.json", "w") as f:
    json.dump({
        "account_id": account_id,
        "device_id":  da["deviceId"],
        "secret":     da["secret"],
        "client_id":  ANDROID_CLIENT_ID,
        "client_secret": ANDROID_CLIENT_SECRET
    }, f, indent=2)

print("\nSaved! Run epic.py from now on.")