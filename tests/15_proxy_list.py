"""15 - List the mailboxes the connected user may proxy into, with the granted rights.

The proxy list only names the target mailboxes. The rights are stored on the
target side, so the script logs in as each target (trusted app) and looks up
the user's entry in that mailbox's proxy access list.
"""

from gweasysoap import GWEasySoap
from config import GW_SOAP_URL, GW_USER, GW_TRUSTED_APP_NAME, GW_TRUSTED_APP_KEY, VERIFY_SSL


def format_right(right):
    if right is None:
        return "-"
    return ", ".join(n for n, granted in (("read", right.read), ("write", right.write)) if granted) or "-"


def find_entry(entries, uuid, email):
    for entry in entries:
        if uuid and entry.uuid == uuid:
            return entry
        if entry.email and email and entry.email.lower() == email.lower():
            return entry
    return None


with GWEasySoap.connect_trusted_app(
    GW_SOAP_URL, GW_USER, GW_TRUSTED_APP_NAME, GW_TRUSTED_APP_KEY, verify_ssl=VERIFY_SSL
) as gw:
    me = gw.whoami()
    targets = gw.get_proxy_list()

print(f"{GW_USER} has proxy access to {len(targets)} mailbox(es):")

for target in targets:
    print()
    print(f"{target.display_name} <{target.email}>")
    target_gw = GWEasySoap(verify_ssl=VERIFY_SSL)
    if not target_gw.login_trusted_app(GW_SOAP_URL, target.email, GW_TRUSTED_APP_NAME, GW_TRUSTED_APP_KEY):
        print("  Login failed")
        continue
    with target_gw:
        entry = find_entry(target_gw.get_proxy_access_list(), me.uuid, me.email)

    if entry is None:
        print("  No access entry found")
        continue
    print(f"  mail:        {format_right(entry.mail)}")
    print(f"  appointment: {format_right(entry.appointment)}")
    print(f"  note:        {format_right(entry.note)}")
    print(f"  task:        {format_right(entry.task)}")
