"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool takes no arguments."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


def _load_my_expense_claims(asker_id: str) -> list[dict]:
    """Load expense claims for the given employee, newest first.
    
    Args:
        asker_id: The employee ID whose claims to retrieve
        
    Returns:
        List of claim dictionaries with all CSV fields, sorted by expense_date descending
        
    Raises:
        RuntimeError: If the data file is missing
    """
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    
    if not csv_path.exists():
        error_msg = f"Data file not found: {csv_path}"
        logger.error(error_msg)
        raise RuntimeError(error_msg)
    
    claims = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == asker_id:
                claims.append(row)
    
    # Sort by expense_date descending (newest first)
    claims.sort(key=lambda c: c["expense_date"], reverse=True)
    
    logger.info("Loaded %d claims for %s", len(claims), asker_id)
    return claims


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.
    
    Takes no input. Returns a JSON list of the employee's expense claims, newest first (sorted by
    expense_date). Each claim has: claim_id (e.g. EXP-0033), employee_id, expense_date (YYYY-MM-DD),
    vendor, category, amount (number in rupees), status, decided_by, and submitted_on (YYYY-MM-DD).
    """
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if not asker_id:
        raise RuntimeError("No asker_id in request context. Cannot retrieve claims without knowing who is asking.")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    claims = _load_my_expense_claims(asker_id)
    return json.dumps(claims, ensure_ascii=False)


