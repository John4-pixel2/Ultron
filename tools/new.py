def call_ai_with_retry(
    client: Any, history: List[Dict[str, str]], use_tools: bool = False
) -> Dict[str, Any]:
    """
    UPGRADE: Uses the standardized client interface to call the AI.
    This function now correctly handles the full tool-use conversation flow.
    """
    api_params = {"model": client.model, "messages": history}
    if use_tools:
        api_params["tools"] = TOOLS
        api_params["tool_choice"] = "auto"
    try:
        response = client._execute_chat_completion(api_params)
        return response
    except Exception as e:
        return {"error": str(e), "success": False}
