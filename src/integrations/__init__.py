"""
Integration handlers for various services.
"""
import httpx
from typing import Dict, Any, Optional, Callable


# Integration registry
INTEGRATIONS: Dict[str, Callable] = {}


def register(name: str):
    """Decorator to register an integration handler."""
    def decorator(func: Callable):
        INTEGRATIONS[name] = func
        return func
    return decorator


@register("http")
@register("webhook")
async def http_handler(action: str, config: Dict, context: Dict) -> Dict:
    """Handle HTTP/Webhook requests."""
    url = config.get("url") or config.get("webhook_url")
    method = config.get("method", "POST").upper()
    
    if action == "fetch":
        method = "GET"
    
    headers = config.get("headers", {})
    body = config.get("body") or config.get("data")
    
    async with httpx.AsyncClient() as client:
        response = await client.request(
            method=method,
            url=url,
            headers=headers,
            json=body if isinstance(body, dict) else None,
            text=body if isinstance(body, str) else None
        )
        
        return {
            "status": response.status_code,
            "body": response.text[:500] if response.text else None
        }


@register("slack")
async def slack_handler(action: str, config: Dict, context: Dict) -> Dict:
    """Handle Slack notifications."""
    webhook_url = config.get("webhook_url") or config.get("url")
    message = config.get("message") or config.get("text")
    
    if not webhook_url:
        return {"error": "Slack webhook URL required"}
    
    async with httpx.AsyncClient() as client:
        response = await client.post(webhook_url, json={"text": message})
        
        return {
            "status": response.status_code,
            "success": response.status_code == 200
        }


@register("email")
@register("gmail")
async def email_handler(action: str, config: Dict, context: Dict) -> Dict:
    """Handle email sending (placeholder)."""
    # Would integrate with SendGrid, AWS SES, etc.
    return {
        "status": "not_implemented",
        "message": "Email integration requires SMTP configuration"
    }


@register("google_sheets")
async def google_sheets_handler(action: str, config: Dict, context: Dict) -> Dict:
    """Handle Google Sheets operations (placeholder)."""
    # Would use google-api-python-client
    return {
        "status": "not_implemented",
        "message": "Google Sheets integration requires service account"
    }


@register("typeform")
async def typeform_handler(action: str, config: Dict, context: Dict) -> Dict:
    """Handle Typeform webhooks."""
    # Would parse Typeform webhook payload
    return {
        "status": "not_implemented",
        "message": "Typeform integration requires webhook setup"
    }


@register("discord")
async def discord_handler(action: str, config: Dict, context: Dict) -> Dict:
    """Handle Discord webhooks."""
    webhook_url = config.get("webhook_url") or config.get("url")
    message = config.get("message") or config.get("content")
    
    if not webhook_url:
        return {"error": "Discord webhook URL required"}
    
    async with httpx.AsyncClient() as client:
        response = await client.post(webhook_url, json={"content": message})
        
        return {
            "status": response.status_code,
            "success": response.status_code == 204
        }


@register("telegram")
async def telegram_handler(action: str, config: Dict, context: Dict) -> Dict:
    """Handle Telegram Bot API."""
    bot_token = config.get("bot_token")
    chat_id = config.get("chat_id")
    message = config.get("message")
    
    if not bot_token or not chat_id:
        return {"error": "Telegram bot_token and chat_id required"}
    
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    
    async with httpx.AsyncClient() as client:
        response = await client.post(url, json={
            "chat_id": chat_id,
            "text": message
        })
        
        return {
            "status": response.status_code,
            "success": response.status_code == 200
        }


@register("notion")
async def notion_handler(action: str, config: Dict, context: Dict) -> Dict:
    """Handle Notion API (placeholder)."""
    return {
        "status": "not_implemented",
        "message": "Notion integration requires API key"
    }


@register("airtable")
async def airtable_handler(action: str, config: Dict, context: Dict) -> Dict:
    """Handle Airtable API (placeholder)."""
    return {
        "status": "not_implemented",
        "message": "Airtable integration requires API key"
    }


def get_integration(name: str) -> Optional[Callable]:
    """Get an integration handler by name."""
    return INTEGRATIONS.get(name.lower())


def list_integrations() -> list:
    """List all available integrations."""
    return list(INTEGRATIONS.keys())
