from .llamacpp_client_node import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

__all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAME_MAPPINGS']

from .llamacpp_client_node import LlamaCppClientNode
_original_process_request = LlamaCppClientNode.process_request

def _extract_completion(response):
    if isinstance(response, dict):
        return response.get("content") or ""
    return response

def _extract_chat(response):
    if not isinstance(response, dict):
        return response
    try:
        return response["choices"][0]["message"]["content"] or ""
    except (KeyError, IndexError, TypeError):
        return response.get("content") or ""

def _patched_process_request(self, *args, **kwargs):
    response, raw_response, error, status_code = _original_process_request(self, *args, **kwargs)
    endpoint = kwargs.get("endpoint")
    if endpoint is None and len(args) > 1:
        endpoint = args[1]
    if endpoint in ("completion", "chat_completions") and not error and isinstance(response, dict):
        response = _extract_completion(response) if endpoint == "completion" else _extract_chat(response)
    return response, raw_response, error, status_code

LlamaCppClientNode.process_request = _patched_process_request
