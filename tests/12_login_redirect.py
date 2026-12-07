"""12 - Log in as a user on a different POA and confirm the redirect worked.

GW_REDIRECT_USER lives on another post office, so the POA at GW_SOAP_URL
answers the login with a redirect to the user's home POA. This drives the
login at a lower level than the connect_* factories so we can actually see
the redirect that gets issued, even if the follow-up login fails.
"""

from urllib.parse import urlsplit

from gweasysoap import GWEasySoap
from gwsoap.types.TrustedApplication import TrustedApplication
from config import GW_SOAP_URL, GW_REDIRECT_USER, GW_TRUSTED_APP_NAME, GW_TRUSTED_APP_KEY, VERIFY_SSL


gw = GWEasySoap(verify_ssl=VERIFY_SSL)
auth = TrustedApplication(
    username=GW_REDIRECT_USER, name=GW_TRUSTED_APP_NAME, key=GW_TRUSTED_APP_KEY
)

# First, the raw login against the configured POA - this is what carries the
# redirect when the mailbox lives elsewhere.
resp = gw._attempt_login(GW_SOAP_URL, auth)
redirect = resp.redirect_to_host if resp else None

if redirect:
    host = redirect[0]
    print(f"Redirect issued -> {host.ip_address}:{host.port}")
else:
    print("No redirect issued by the POA for this user.")

# Now run the real, redirect-following login the library exposes.
try:
    ok = gw.login_trusted_app(GW_SOAP_URL, GW_REDIRECT_USER,
                              GW_TRUSTED_APP_NAME, GW_TRUSTED_APP_KEY)
finally:
    pass

if ok:
    start = urlsplit(GW_SOAP_URL).netloc
    landed = urlsplit(gw.client._endpoint).netloc
    print(f"Logged in as: {gw.user_name} <{gw.user_email}>")
    print(f"Started at:   {start}")
    print(f"Ended up at:  {landed}")
    print("OK - redirect was followed."
          if landed != start else "NOTE - same POA, no redirect needed.")
    gw.logout()
else:
    print("Login failed after the redirect (user/key not valid on the home POA?).")
