"""
MiniMax video generation for TieOut - creates narrated findings briefings.

Uses MiniMax's video generation API to produce a partner-ready
summary of discrepancies found across the engagement documents.
"""

from __future__ import annotations

import logging
import os
import time

import httpx

logger = logging.getLogger(__name__)

MINIMAX_API_BASE = "https://api.minimaxi.chat/v1"
MINIMAX_GROUP_ID = os.environ.get("MINIMAX_GROUP_ID", "")
MINIMAX_API_KEY = os.environ.get("MINIMAX_API_KEY", "")


async def generate_video_briefing(
    findings_text: str,
    company: str = "the engagement",
) -> dict:
    """
    Generate a narrated video briefing of findings using MiniMax.

    Args:
        findings_text: Text summary of all findings to narrate
        company: Company name for the briefing

    Returns:
        dict with video_url, status, and metadata
    """
    if not MINIMAX_API_KEY:
        return {
            "status": "error",
            "message": "MINIMAX_API_KEY not configured. Set it in your environment.",
            "findings_text": findings_text,
        }

    # Build the script for the video
    script = (
        f"Here is a summary of findings from the TieOut financial due diligence review "
        f"for {company}. {findings_text}"
    )

    # Truncate script if too long for the API
    if len(script) > 2000:
        script = script[:1997] + "..."

    async with httpx.AsyncClient(timeout=120.0) as client:
        # Step 1: Submit video generation task
        try:
            response = await client.post(
                f"{MINIMAX_API_BASE}/video_generation",
                headers={
                    "Authorization": f"Bearer {MINIMAX_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "video-01",
                    "prompt": script,
                },
            )
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as e:
            logger.error(f"MiniMax API error: {e}")
            return {
                "status": "error",
                "message": f"MiniMax API request failed: {e}",
                "findings_text": findings_text,
            }

        task_id = result.get("task_id")
        if not task_id:
            return {
                "status": "error",
                "message": "No task_id returned from MiniMax",
                "raw_response": result,
                "findings_text": findings_text,
            }

        # Step 2: Poll for completion
        for _ in range(60):  # Max 5 minutes of polling
            time.sleep(5)
            try:
                status_response = await client.get(
                    f"{MINIMAX_API_BASE}/query/video_generation",
                    headers={"Authorization": f"Bearer {MINIMAX_API_KEY}"},
                    params={"task_id": task_id},
                )
                status_response.raise_for_status()
                status_data = status_response.json()
            except httpx.HTTPError as e:
                logger.warning(f"Poll error: {e}")
                continue

            status = status_data.get("status", "")
            if status == "Success":
                file_id = status_data.get("file_id", "")
                download_url = status_data.get("download_url", "")
                return {
                    "status": "success",
                    "video_url": download_url,
                    "file_id": file_id,
                    "task_id": task_id,
                    "findings_text": findings_text,
                }
            elif status in ("Fail", "Failed"):
                return {
                    "status": "error",
                    "message": f"Video generation failed: {status_data}",
                    "findings_text": findings_text,
                }

        return {
            "status": "timeout",
            "message": "Video generation timed out after 5 minutes",
            "task_id": task_id,
            "findings_text": findings_text,
        }


async def check_minimax_status() -> dict:
    """Quick health check for MiniMax API connectivity."""
    if not MINIMAX_API_KEY:
        return {"available": False, "reason": "MINIMAX_API_KEY not set"}
    return {"available": True, "reason": "API key configured"}
