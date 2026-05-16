import requests, time, json

DELAY = 1.0

def get_token():
    da = json.load(open("device_auth.json"))
    while True:
        r = requests.post(
            "https://account-public-service-prod.ol.epicgames.com/account/api/oauth/token",
            auth=(da["client_id"], da["client_secret"]),
            data={
                "grant_type": "device_auth",
                "account_id": da["account_id"],
                "device_id":  da["device_id"],
                "secret":     da["secret"],
                "token_type": "eg1"
            }
        )
        d = r.json()
        if "access_token" in d:
            return d["access_token"], d["account_id"]
        print(f"  [!] Token error: {d.get('errorCode')} — retrying in 5s...")
        time.sleep(5)

def get_friends(token, account_id):
    r = requests.get(
        f"https://friends-public-service-prod.ol.epicgames.com/friends/api/v1/{account_id}/friends",
        headers={"Authorization": f"Bearer {token}"}, timeout=15
    )
    return r.json() if r.status_code == 200 else []

def remove_friend(token, account_id, friend_id):
    r = requests.delete(
        f"https://friends-public-service-prod.ol.epicgames.com/friends/api/v1/{account_id}/friends/{friend_id}",
        headers={"Authorization": f"Bearer {token}"}, timeout=15
    )
    return r.status_code, r.json() if r.content else {}

def countdown(seconds):
    while seconds > 0:
        mins, secs = divmod(seconds, 60)
        print(f"\r  [waiting] {mins:02d}:{secs:02d} remaining...   ", end="", flush=True)
        time.sleep(1)
        seconds -= 1
    print()

def main():
    print("=" * 50)
    print("  Epic Games - Bulk Friend Remover")
    print("=" * 50)

    token, account_id = get_token()
    print(f"\n[+] Logged in! Account ID: {account_id}")

    friends = get_friends(token, account_id)
    total = len(friends)

    if total == 0:
        print("\n  You have no friends to remove.")
        return

    print(f"\n  You have {total} friend{'s' if total != 1 else ''}.")
    print("\n[!] WARNING: This will remove ALL friends!")
    if input("    Type 'yes' to confirm: ").strip().lower() != "yes":
        print("Cancelled.")
        return

    removed = failed = 0

    while True:
        friends = get_friends(token, account_id)
        if not friends:
            print("\n" + "=" * 50)
            print(f"  Done! Removed {removed} friends.")
            if failed: print(f"  Failed: {failed}")
            print("=" * 50)
            break

        for i, f in enumerate(friends, 1):
            fid   = f.get("accountId", "")
            fname = f.get("displayName", fid[:8])
            current = removed + i
            print(f"  [{current:>3}/{total}] {fname}...", end=" ", flush=True)

            while True:
                status, resp = remove_friend(token, account_id, fid)

                if status in [200, 204]:
                    print("OK")
                    removed += 1
                    break

                error = resp.get("errorCode", "")

                if status == 429 or "throttled" in error:
                    vars = resp.get("messageVars", [])
                    wait = int(vars[0]) if vars else 60
                    wait = min(wait, 600)
                    print(f"[throttled]")
                    print(f"\n  Epic is rate limiting — waiting {wait}s ({wait//60}m {wait%60}s)")
                    countdown(wait)
                    print(f"  Resuming... [{removed}/{total}]")
                    continue

                elif "unauthorized" in error or "authentication_failed" in error or status == 401:
                    print("[token expired] refreshing...", end=" ", flush=True)
                    token, _ = get_token()
                    continue

                else:
                    print(f"FAILED ({status}: {error})")
                    failed += 1
                    break

            time.sleep(DELAY)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nStopped by user.")