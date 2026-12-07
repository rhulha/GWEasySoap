"""17 - List the mailbox rules and create an auto-reply rule (modifies the mailbox).

Rules are not wrapped by GWEasySoap, so this uses the raw gwsoap requests on
``gw.client``. The rule is created disabled; enable it in the client to try it.
"""

from gweasysoap import GWEasySoap
from gwsoap.methods.CreateItemRequest import CreateItemRequest
from gwsoap.methods.GetRuleListRequest import GetRuleListRequest
from gwsoap.types.Execution import Execution
from gwsoap.types.Rule import Rule
from gwsoap.types.RuleAction import RuleAction
from gwsoap.types.RuleActionList import RuleActionList
from gwsoap.types.RuleActionType import RuleActionType
from config import GW_SOAP_URL, GW_USER, GW_TRUSTED_APP_NAME, GW_TRUSTED_APP_KEY, VERIFY_SSL

RULE_NAME = "gweasysoap auto-reply"
MESSAGE = "I am currently out of the office. This reply was set up by the gweasysoap test suite."


def get_rules(gw):
    response = gw.client.get_rule_list(GetRuleListRequest(), gw._ctx)
    return response.rules.rule if response.rules else []


with GWEasySoap.connect_trusted_app(
    GW_SOAP_URL, GW_USER, GW_TRUSTED_APP_NAME, GW_TRUSTED_APP_KEY, verify_ssl=VERIFY_SSL
) as gw:
    rules = get_rules(gw)
    print(f"{len(rules)} rule(s):")
    for r in rules:
        actions = [a.type.value for a in r.actions.action if a.type] if r.actions else []
        print(f"  {r.name}  enabled={r.enabled} execution={r.execution} types={r.types} actions={actions}")

    if any(r.name == RULE_NAME for r in rules):
        raise SystemExit(f"Rule '{RULE_NAME}' already exists")

    rule = Rule(
        name=RULE_NAME,
        execution=Execution.NEW,
        types="Mail",
        enabled=False,
        actions=RuleActionList(action=[RuleAction(type=RuleActionType.REPLYWITHTEXT, message=MESSAGE)]),
    )
    gw._raise_on_bad_status(gw.client.create_item(CreateItemRequest(item=rule), gw._ctx), "create_rule")

    if any(r.name == RULE_NAME for r in get_rules(gw)):
        print(f"OK: rule '{RULE_NAME}' created")
    else:
        raise SystemExit(f"FAILED: rule '{RULE_NAME}' not found after create")
