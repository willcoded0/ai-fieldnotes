"""Reuse William's existing personal chatbot without exposing model controls."""

import hashlib
import json
import socket
import urllib.error
import urllib.request

from django.core.cache import cache
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .models import Project
from .portfolio_facts import answer_from_public_pages


CHATBOT_URL = 'https://ollama.batmap.win/api/portfolio-chat'
MAX_BODY_BYTES = 16384
MAX_MESSAGES = 9
MAX_MESSAGE_CHARS = 1000
MAX_REPLY_BYTES = 65536
REQUEST_TIMEOUT = 25
REQUESTS_PER_MINUTE = 12
OFFLINE_CACHE_KEY = 'portfolio-assistant:upstream-offline'


def error_response(message, status):
    return JsonResponse({'error': message}, status=status)


def offline_response(messages):
    cache.add(OFFLINE_CACHE_KEY, True, timeout=30)
    return JsonResponse({
        'reply': answer_from_public_pages(messages),
        'source': 'published-portfolio',
        'notice': 'The self-hosted AI is offline. This answer uses only William\'s published portfolio.',
    })


def rate_limited(request):
    # The CSRF secret gives each browser its own bucket without storing chats,
    # trusting arbitrary forwarded-IP headers, or creating a database session.
    identity = request.META.get('CSRF_COOKIE') or request.META.get('REMOTE_ADDR', '')
    digest = hashlib.sha256(identity.encode()).hexdigest()
    key = 'portfolio-assistant:' + digest
    if cache.add(key, 1, timeout=60):
        return False
    try:
        return cache.incr(key) > REQUESTS_PER_MINUTE
    except ValueError:
        # The key can expire between add and incr.
        cache.add(key, 1, timeout=60)
        return False


def public_project_context():
    """Supplement the existing resume context with this site's public projects."""
    rows = Project.objects.values_list('title', 'summary')[:6]
    facts = '\n'.join(f'{title[:60]}: {summary[:100]}' for title, summary in rows)
    return ('Current public Field Notes portfolio project facts:\n' + facts)[:1200]


@never_cache
@require_POST
def assistant(request):
    if request.content_type != 'application/json':
        return error_response('Send your question as JSON.', 415)
    try:
        length = int(request.META.get('CONTENT_LENGTH') or 0)
        if length > MAX_BODY_BYTES or len(request.body) > MAX_BODY_BYTES:
            return error_response('Please start a shorter conversation.', 413)
        payload = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return error_response('Your question could not be read. Please try again.', 400)

    messages = payload.get('messages') if isinstance(payload, dict) else None
    if not isinstance(messages, list) or not 1 <= len(messages) <= MAX_MESSAGES:
        return error_response('Please send a question and a short conversation history.', 400)
    cleaned = []
    for message in messages:
        if not isinstance(message, dict):
            return error_response('Your conversation could not be read.', 400)
        role, content = message.get('role'), message.get('content')
        if role not in ('user', 'assistant') or not isinstance(content, str):
            return error_response('Your conversation could not be read.', 400)
        if not content.strip() or len(content) > MAX_MESSAGE_CHARS:
            return error_response('Please keep each message between 1 and 1,000 characters.', 400)
        cleaned.append({'role': role, 'content': content.strip()})
    if cleaned[-1]['role'] != 'user':
        return error_response('Please end the conversation with your question.', 400)
    if rate_limited(request):
        response = error_response('Please wait a minute before asking another question.', 429)
        response['Retry-After'] = '60'
        return response
    if cache.get(OFFLINE_CACHE_KEY):
        return offline_response(cleaned)

    # This is the same dedicated portfolio endpoint used by William's original
    # site. It owns the model, personal-resume prompt and inference safeguards.
    # Only public project descriptions are added, never private grades or data.
    history = [{'role': 'assistant', 'content': public_project_context()}]
    history.extend(cleaned[:-1][-7:])
    upstream = urllib.request.Request(
        CHATBOT_URL,
        data=json.dumps({'message': cleaned[-1]['content'], 'history': history}).encode(),
        headers={'Content-Type': 'application/json', 'User-Agent': 'Field-Notes-Portfolio/1.0'},
        method='POST',
    )
    try:
        with urllib.request.urlopen(upstream, timeout=REQUEST_TIMEOUT) as response:
            raw = response.read(MAX_REPLY_BYTES + 1)
        if len(raw) > MAX_REPLY_BYTES:
            return error_response('The assistant sent an unreadable reply. Please try again.', 502)
        data = json.loads(raw)
        reply = data.get('reply') if isinstance(data, dict) else None
        if not isinstance(reply, str) or not reply.strip() or len(reply) > 6000:
            return error_response('The assistant sent an unreadable reply. Please try again.', 502)
    except urllib.error.HTTPError as exc:
        if exc.code == 429:
            result = error_response('The assistant is busy. Please try again in a minute.', 429)
            result['Retry-After'] = '60'
            return result
        return offline_response(cleaned)
    except (urllib.error.URLError, TimeoutError, socket.timeout, OSError):
        return offline_response(cleaned)
    except (ValueError, UnicodeDecodeError):
        return error_response('The assistant sent an unreadable reply. Please try again.', 502)
    return JsonResponse({'reply': reply.strip(), 'source': 'self-hosted-ai'})
