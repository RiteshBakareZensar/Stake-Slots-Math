def new_sticky_event(gamestate, payload):
    event = {
        "index": len(gamestate.book.events),
        "type": "newSticky",
        "payload": payload
    }
    gamestate.book.add_event(event)

def reveal_prize_event(gamestate):
    event = {
        "index": len(gamestate.book.events),
        "type": "revealPrize"
    }
    gamestate.book.add_event(event)

def win_info_prize_event(gamestate):
    event = {
        "index": len(gamestate.book.events),
        "type": "winInfoPrize",
        "amount": int(round(gamestate.win_manager.spin_win * 100, 0))
    }
    gamestate.book.add_event(event)
