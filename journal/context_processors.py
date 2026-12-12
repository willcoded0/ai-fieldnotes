import re

from django.conf import settings


# This ID is published on the R Study Buddy project page, not a personal guide.
R_STUDY_BUDDY_ID = '17UCmDJZhF2Y56Fqzrx_l'


def portfolio_chat(request):
    agent = settings.PORTFOLIO_CHATBASE_ID.strip()
    valid = re.fullmatch(r'[A-Za-z0-9_-]{1,80}', agent) and agent != R_STUDY_BUDDY_ID
    return {'portfolio_chatbase_id': agent if valid else ''}
