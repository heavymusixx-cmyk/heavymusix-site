"""
HeavyMusix: make a fresh YouTube sign-in for the GitHub robot. Signs in only; never touches the playlist.

How to use (on the laptop, once):
  1. Save this file into C:\\Playlist Rotator (next to client_secret.json).
  2. In that folder, click the address bar, type  cmd  and press Enter.
  3. Type  python sign_in.py  and press Enter.
  4. A browser opens: choose the HeavyMusix account and click Allow (or Continue).
  5. The new sign-in is copied to your clipboard. Paste it into GitHub:
     repo > Settings > Secrets and variables > Actions > YT_TOKEN > Update.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# Rock mode (Dec 28, 2026): "python sign_in.py rock" signs in the HeavyMusix Rock channel with the rock Google
# project's client_secret_rock.json, for the YT_ROCK_TOKEN secret. Plain "python sign_in.py" stays the metal one.
ROCK = len(sys.argv) > 1 and sys.argv[1].lower() == "rock"
SECRETS = os.path.join(HERE, "client_secret_rock.json" if ROCK else "client_secret.json")
SCOPES = ["https://www.googleapis.com/auth/youtube",
          "https://www.googleapis.com/auth/youtube.force-ssl",  # lets the comment alerts read comment text (Dec 27, 2026)
          "https://www.googleapis.com/auth/yt-analytics.readonly"]  # read-only plays and watch time for our playlists (Dec 28, 2026: "Are people listening from yt?")

if not os.path.exists(SECRETS):
    sys.exit(os.path.basename(SECRETS) + " is not in this folder. Put it next to this file and try again.")
try:
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
except ImportError:
    sys.exit("Missing tools. Run this first, then try again:\n  pip install google-api-python-client google-auth-oauthlib")

creds = InstalledAppFlow.from_client_secrets_file(SECRETS, SCOPES).run_local_server(port=0, prompt="select_account consent")
me = build("youtube", "v3", credentials=creds).channels().list(part="snippet", mine=True).execute().get("items", [])
name = me[0]["snippet"]["title"] if me else "(no channel)"
print(f"\nSigned in as YouTube channel: {name}")
if "heavymusix" not in name.lower().replace(" ", "") or (ROCK != ("rock" in name.lower())):
    sys.exit("That is not the right channel. Run it again and pick " + ("HeavyMusix Rock." if ROCK else "the HeavyMusix (metal) channel, not HeavyMusix Rock."))
if not creds.refresh_token:
    sys.exit("Google did not give a lasting sign-in. Run it again; if it repeats, tell Claude.")
token = creds.to_json()
open(os.path.join(HERE, "token-for-github.txt"), "w").write(token)
try:
    subprocess.run("clip", input=token.encode(), check=True, shell=True)
    print("Copied to your clipboard. Now paste it into GitHub as the " + ("YT_ROCK_TOKEN" if ROCK else "YT_TOKEN") + " secret.")
except Exception:
    print("Open token-for-github.txt in this folder, copy everything in it, and paste it into GitHub as YT_TOKEN.")
print("Then delete token-for-github.txt from this folder.")
