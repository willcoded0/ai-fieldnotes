import re

from django.conf import settings


def portfolio_chat(request):
    agent = settings.PORTFOLIO_CHATBASE_ID.strip()
    valid = re.fullmatch(r'[A-Za-z0-9_-]{1,80}', agent)
    return {'portfolio_chatbase_id': agent if valid else ''}
