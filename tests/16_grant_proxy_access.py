"""16 - Grant GW_PROXY_USER read access to the GW_USER mailbox (modifies the mailbox).

Skips if the access already exists and verifies the entry after creating it.
"""

from gweasysoap import GWEasySoap
from config import GW_SOAP_URL, GW_USER, GW_PROXY_USER, GW_TRUSTED_APP_NAME, GW_TRUSTED_APP_KEY, VERIFY_SSL


def has_access(entries, uuid, email):
    return any(e.uuid == uuid or (e.email and e.email.lower() == email.lower()) for e in entries)


# Log in as the grantee first to get its exact display name, email and uuid
with GWEasySoap.connect_trusted_app(
    GW_SOAP_URL, GW_PROXY_USER, GW_TRUSTED_APP_NAME, GW_TRUSTED_APP_KEY, verify_ssl=VERIFY_SSL
) as gw:
    grantee = gw.whoami()
print(f"Grantee: {grantee.name} <{grantee.email}> uuid={grantee.uuid}")

with GWEasySoap.connect_trusted_app(
    GW_SOAP_URL, GW_USER, GW_TRUSTED_APP_NAME, GW_TRUSTED_APP_KEY, verify_ssl=VERIFY_SSL
) as gw:
    if has_access(gw.get_proxy_access_list(), grantee.uuid, grantee.email):
        raise SystemExit(f"SKIPPED: {grantee.email} already has proxy access to {GW_USER}")

    entry_id = gw.create_proxy_access(grantee.email, display_name=grantee.name, read=True, write=False)
    print(f"create_proxy_access returned id: {entry_id!r}")

    if has_access(gw.get_proxy_access_list(), grantee.uuid, grantee.email):
        print(f"OK: {grantee.email} now has read access to {GW_USER}")
    else:
        raise SystemExit("FAILED: entry not in the proxy access list after create")
