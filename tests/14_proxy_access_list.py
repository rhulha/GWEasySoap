"""14 - List who has proxy access to the connected mailbox, and with which rights."""

from gweasysoap import GWEasySoap
from config import GW_SOAP_URL, GW_USER, GW_TRUSTED_APP_NAME, GW_TRUSTED_APP_KEY, VERIFY_SSL


def format_right(right):
    if right is None:
        return "--"
    return ("R" if right.read else "-") + ("W" if right.write else "-")


def format_misc(misc):
    if misc is None:
        return ""
    flags = (("alarms", misc.alarms), ("notify", misc.notify),
             ("read_hidden", misc.read_hidden), ("setup", misc.setup),
             ("setup_security", misc.setup_security), ("folders", misc.folders),
             ("rules", misc.rules))
    return ",".join(name for name, granted in flags if granted)


with GWEasySoap.connect_trusted_app(
    GW_SOAP_URL, GW_USER, GW_TRUSTED_APP_NAME, GW_TRUSTED_APP_KEY, verify_ssl=VERIFY_SSL
) as gw:
    entries = gw.get_proxy_access_list()

print(f"{len(entries)} proxy access entry/entries on {GW_USER}:")
print(f"{'mail':4} {'appt':4} {'note':4} {'task':4}  who")
for entry in entries:
    who = f"{entry.display_name} <{entry.email}>" if entry.email else entry.display_name
    rights = " ".join(f"{format_right(r):4}" for r in (entry.mail, entry.appointment, entry.note, entry.task))
    misc = format_misc(entry.misc)
    print(f"{rights}  {who}" + (f"  [{misc}]" if misc else ""))
