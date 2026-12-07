"""13 - List the user's address books and export "Frequent Contacts" to CSV."""

import csv

from gweasysoap import GWEasySoap
from gwsoap.methods.GetAddressBookListRequest import GetAddressBookListRequest
from gwsoap.types.Contact import Contact
from config import GW_SOAP_URL, GW_USER, GW_TRUSTED_APP_NAME, GW_TRUSTED_APP_KEY, VERIFY_SSL

OUT_FILE = f"frequent_contacts_{GW_USER}.csv"


def row_for(item):
    row = {
        "type": type(item).__name__,
        "name": item.name or "",
        "display_name": "",
        "first_name": "",
        "last_name": "",
        "email": getattr(item, "email", None) or "",
        "phones": "",
        "department": "",
        "title": "",
        "comment": item.comment or "",
    }
    if isinstance(item, Contact):
        if item.full_name:
            row["display_name"] = item.full_name.display_name or ""
            row["first_name"] = item.full_name.first_name or ""
            row["last_name"] = item.full_name.last_name or ""
        if item.email_list:
            primary = item.email_list.primary
            emails = [e for e in item.email_list.email or [] if e != primary]
            row["email"] = ", ".join(([primary] if primary else []) + emails)
        if item.phone_list:
            row["phones"] = ", ".join(
                f"{p.type.value if p.type else ''}: {p.value}" for p in item.phone_list.phone if p.value
            )
        if item.office_info:
            row["department"] = item.office_info.department or ""
            row["title"] = item.office_info.title or ""
    return row


with GWEasySoap.connect_trusted_app(
    GW_SOAP_URL, GW_USER, GW_TRUSTED_APP_NAME, GW_TRUSTED_APP_KEY, verify_ssl=VERIFY_SSL
) as gw:
    response = gw.client.get_address_book_list(GetAddressBookListRequest(), gw._ctx)
    books = response.books.book if response.books else []

    print("Address books:")
    for b in books:
        print(f"  {b.name}  (personal={b.is_personal}, frequent={b.is_frequent_contacts})")

    # The flag is language independent; the name is localized ("Frequent Contacts", "Häufig benutzte Kontakte", ...)
    book = next((b for b in books if b.is_frequent_contacts), None)
    if book is None:
        raise SystemExit("Frequent contacts address book not found")

    rows = [row_for(i) for i in gw.get_items(book.id)]
    with open(OUT_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["name"], delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} entries from '{book.name}' written to {OUT_FILE}")
