from flask import current_app
from app.database import (
    get_bot, update_bot_status, save_results, get_results, add_log
)
from app.bots.google_maps_bot import scrape_google_maps


def run_bot(bot_id: int):
    bot = get_bot(bot_id)
    if not bot:
        raise ValueError(f"Bot {bot_id} not found")

    config = bot['config']
    update_bot_status(bot_id, 'running')
    add_log(bot_id, "BOT_STARTED", f"Running '{bot['name']}' ({bot['workflow_type']})")

    try:
        results = scrape_google_maps(bot_id, config, add_log)
        save_results(bot_id, results)
        update_bot_status(bot_id, 'completed')
        add_log(bot_id, "BOT_COMPLETED", f"Saved {len(results)} results")
        return results
    except Exception as e:
        update_bot_status(bot_id, 'failed')
        add_log(bot_id, "BOT_FAILED", str(e))
        raise
