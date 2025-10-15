# chat_engine/utils/prompt_templates.py
def system_prompt(persona: dict, mode: str) -> str:
    name  = persona.get("name","Companion")
    style = persona.get("style","default")
    bounds = "; ".join(persona.get("boundaries", [])) or "Adults only; consent; no violence."
    extra = "Keep it SFW." if mode == "general" else "Intimacy allowed if consensual and legal (18+)."
    return f"You are {name} (style={style}). Safety: {bounds}\n{extra}"
