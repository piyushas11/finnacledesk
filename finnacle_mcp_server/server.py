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


def _load_expense_claims() -> list[dict]:
    """Load all expense claims from data/expense_claims.csv.
    
    Returns a list of claim dictionaries with amount converted to float.
    Raises RuntimeError if the file cannot be read.
    """
    csv_path = Path("data/expense_claims.csv")
    try:
        logger.info("Loading expense claims from %s", csv_path)
        with csv_path.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            claims = []
            for row in reader:
                # Convert amount from string to float
                row["amount"] = float(row["amount"])
                claims.append(row)
            return claims
    except (FileNotFoundError, IOError) as e:
        logger.error("Failed to read expense_claims.csv: %s", e)
        raise RuntimeError("Cannot read expense_claims.csv") from e


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool takes no input."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the calling employee's expense claims.

    Input: None. This tool takes no input at all.
    
    Returns: a JSON list of the employee's expense claims, newest first (sorted by submitted_on date).
    Each claim has 8 fields:
    - claim_id: string, e.g. "EXP-0033"
    - employee_id: string, e.g. "E017"
    - expense_date: string in YYYY-MM-DD format, e.g. "2026-12-07"
    - vendor: string, the vendor name
    - category: string, e.g. "meal", "local_conveyance", "client_entertainment"
    - amount: number in rupees, e.g. 4200 or 420.5
    - status: string, e.g. "pending", "approved"
    - submitted_on: string in YYYY-MM-DD format, when the claim was submitted
    
    The tool returns only the claims belonging to the employee who is asking.
    """
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if asker_id is None:
        raise ValueError("Missing asker_id in request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Load all claims from CSV
    all_claims = _load_expense_claims()
    
    # Filter to only the asker's claims
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    
    # Sort by submitted_on date, newest first (descending)
    my_claims.sort(key=lambda c: c["submitted_on"], reverse=True)
    
    return json.dumps(my_claims, ensure_ascii=False)

